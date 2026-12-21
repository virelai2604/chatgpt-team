"""MCP server for the relay: the replacement for the Custom GPT Actions path.

Why this exists
---------------
Custom GPTs retire on 2026-12-11, and their custom Actions do not migrate to
ChatGPT plugins. OpenAI's migration guidance is to rebuild an Action as a
remote MCP server. Until then, ChatGPT reached this relay by importing
`/openapi.actions.json` into a Custom GPT. This module offers the same curated
surface as MCP tools over Streamable HTTP at `/mcp`.

Design
------
* **One code path.** Every tool calls the relay's own HTTP routes in-process
  (httpx `ASGITransport`), so path rewriting, error shaping and upstream
  forwarding stay in exactly one place. The tools add no new upstream logic.
* **Auth is the relay's.** `/mcp` is not in `RelayAuthMiddleware`'s public
  list, so it requires the relay key (`Authorization: Bearer <RELAY_KEY>` or
  `X-Relay-Key`) whenever relay auth is enabled. In-process tool calls carry the
  same key. Whether ChatGPT can send a static key depends on how the plugin is
  published. See `reference/openai/01_OpenAI_Docs_Summaries/12-apps-sdk.md`.
* **Stateless + JSON responses.** No server-side MCP sessions, so the service
  survives Render restarts and scale-out. None of the tools stream.
* **Curated, not exhaustive.** Mirrors `actions_openapi_groups` in
  `app/api/tools_api.py`, minus file uploads (which need multipart bytes the
  MCP tool-call shape does not carry). Image variations and Sora video are not
  served at all: both were shut down upstream in 2026.

`search` and `fetch` use the shape ChatGPT expects for knowledge sources:
`search` returns `{"results": [{"id", "title", "url"}]}` and `fetch` returns
`{"id", "title", "text", "url", "metadata"}`.
"""

from __future__ import annotations

import base64
import contextlib
import json
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx
from fastapi import FastAPI
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.utilities.types import Image
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.types import ToolAnnotations
from starlette.routing import Route
from starlette.types import Receive, Scope, Send

from app.core.config import settings
from app.core.strict_json import unique_json_object

MCP_PATH = "/mcp"
IMAGE_MODEL = "gpt-image-2.6-sunburst"

_READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
# Calls that spend OpenAI credits but change no stored state.
_GENERATIVE = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)


def _internal_headers() -> Dict[str, str]:
    key = settings.RELAY_KEY or ""
    return {"Authorization": f"Bearer {key}"} if key else {}


def _error_text(resp: httpx.Response) -> str:
    try:
        body = resp.json()
    except ValueError:
        return f"HTTP {resp.status_code}: {resp.text[:500]}"
    err = body.get("error") if isinstance(body, dict) else None
    if isinstance(err, dict):
        msg = err.get("message") or json.dumps(err)[:500]
    elif isinstance(body, dict) and "detail" in body:
        msg = str(body["detail"])[:500]
    else:
        msg = json.dumps(body)[:500]
    return f"HTTP {resp.status_code}: {msg}"


def _output_text(response: Dict[str, Any]) -> str:
    """Join the assistant text parts of a Responses API object."""
    if isinstance(response.get("output_text"), str):
        return response["output_text"]
    parts: List[str] = []
    for item in response.get("output") or []:
        if item.get("type") != "message":
            continue
        for content in item.get("content") or []:
            if content.get("type") == "output_text" and isinstance(content.get("text"), str):
                parts.append(content["text"])
    return "".join(parts)


def build_mcp_server(app: FastAPI) -> MCPServer:
    """Build the MCP server whose tools call `app` in-process."""

    mcp = MCPServer(
        name="chatgpt-team-relay",
        title="ChatGPT Team Relay",
        version="1.0.0",
        instructions=(
            "Private relay to the OpenAI API for the owner's team. Use `search` and `fetch` "
            "for the BIFL knowledge base, `create_response` to ask another OpenAI model, "
            "`create_embedding` for vectors, and `generate_image` for images."
        ),
    )

    @contextlib.asynccontextmanager
    async def _client() -> AsyncIterator[httpx.AsyncClient]:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://relay.internal",
            headers=_internal_headers(),
            timeout=float(getattr(settings, "RELAY_TIMEOUT", 120) or 120),
        ) as client:
            yield client

    async def _call(method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        async with _client() as client:
            resp = await client.request(method, path, json=payload)
        if resp.status_code >= 400:
            raise ToolError(_error_text(resp))
        try:
            data = resp.json()
        except ValueError as exc:
            raise ToolError(f"Relay returned non-JSON for {path}") from exc
        if not isinstance(data, dict):
            raise ToolError(f"Relay returned unexpected JSON for {path}")
        return data

    @mcp.tool(title="Relay health", annotations=_READ_ONLY)
    async def relay_health() -> Dict[str, Any]:
        """Report whether the relay is up and which default model it uses. Makes no upstream call."""
        return await _call("GET", "/v1/health")

    @mcp.tool(title="List models", annotations=_READ_ONLY)
    async def list_models() -> Dict[str, Any]:
        """List the model ids the relay's OpenAI key can use."""
        data = await _call("GET", "/v1/models")
        rows = data.get("data")
        if not isinstance(rows, list) or any(
            not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip()
            for row in rows
        ):
            raise ToolError("Relay returned invalid model inventory")
        ids = sorted({row["id"] for row in rows})
        if data.get("source") == "test_fixture":
            return {"models": ids, "count": len(ids), "source": "test_fixture"}
        return {"models": ids, "count": len(ids)}

    @mcp.tool(title="Search BIFL knowledge", annotations=_READ_ONLY)
    async def search(query: str) -> Dict[str, Any]:
        """Search the owner's BIFL knowledge base. Returns ids to pass to `fetch`."""
        data = await _call("POST", "/v1/bifl/search", {"query": query, "limit": 20})
        results = []
        seen = set()
        if not isinstance(data, dict):
            data = {}
        items = data.get("results")
        if not isinstance(items, list):
            items = []
        for item in items:
            if not isinstance(item, dict):
                continue
            file_id = item.get("file_id")
            if not isinstance(file_id, str) or not file_id.strip() or file_id in seen:
                continue
            seen.add(file_id)
            results.append(
                {
                    "id": file_id,
                    "title": item.get("filename") or file_id,
                    "url": f"https://ai.lafiel.me/v1/bifl/fetch#{file_id}",
                }
            )
            if len(results) >= 10:
                break
        out: Dict[str, Any] = {"results": results}
        if data.get("note"):
            out["note"] = data["note"]
        return out

    @mcp.tool(title="Fetch BIFL document", annotations=_READ_ONLY)
    async def fetch(id: str) -> Dict[str, Any]:
        """Fetch the full text of a BIFL document by the id `search` returned."""
        meta = await _call("POST", "/v1/bifl/fetch", {"file_id": id})
        record = meta.get("record") or {}
        text = ""
        vs = (await _call("GET", "/v1/bifl/health")).get("vector_store_id")
        if vs:
            async with _client() as client:
                resp = await client.get(f"/v1/vector_stores/{vs}/files/{id}/content")
            if not 200 <= resp.status_code < 300:
                raise ToolError("BIFL upstream content fetch failed")
            try:
                body = resp.json(object_pairs_hook=unique_json_object)
            except ValueError as exc:
                raise ToolError("BIFL upstream content returned non-JSON") from exc
            parts = body.get("data") if isinstance(body, dict) else None
            if not isinstance(parts, list) or any(
                not isinstance(part, dict)
                or part.get("type") != "text"
                or not isinstance(part.get("text"), str)
                for part in parts
            ):
                raise ToolError("BIFL upstream content returned invalid result shape")
            text = "\n".join(part["text"] for part in parts)
        return {
            "id": id,
            "title": record.get("filename") or id,
            "text": text,
            "url": f"https://ai.lafiel.me/v1/bifl/fetch#{id}",
            "metadata": {k: record.get(k) for k in ("bytes", "created_at", "purpose") if k in record},
        }

    @mcp.tool(title="Ask an OpenAI model", annotations=_GENERATIVE)
    async def create_response(
        input: str,
        model: Optional[str] = None,
        instructions: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Send a prompt to the OpenAI Responses API and return the reply text.

        `model` defaults to the relay's DEFAULT_MODEL. Nothing is stored upstream (`store: false`).
        """
        payload: Dict[str, Any] = {
            "model": model or settings.DEFAULT_MODEL,
            "input": input,
            "store": False,
        }
        if instructions:
            payload["instructions"] = instructions
        if max_output_tokens:
            payload["max_output_tokens"] = max_output_tokens
        data = await _call("POST", "/v1/responses", payload)
        return {
            "id": data.get("id"),
            "model": data.get("model"),
            "status": data.get("status"),
            "text": _output_text(data),
            "usage": data.get("usage"),
        }

    @mcp.tool(title="Create embedding", annotations=_GENERATIVE)
    async def create_embedding(input: str, model: str = "text-embedding-3-small") -> Dict[str, Any]:
        """Embed one text with the OpenAI Embeddings API."""
        data = await _call("POST", "/v1/embeddings", {"input": input, "model": model})
        first = (data.get("data") or [{}])[0]
        vector = first.get("embedding") or []
        return {"model": data.get("model"), "dimensions": len(vector), "embedding": vector, "usage": data.get("usage")}

    # gpt-image-1 was shut down on 2026-10-23 (spec @21ddab3, x-openai-enum-deprecations),
    # so the old default failed every call. gpt-image-2.6-sunburst is the current
    # default of OpenAI's own image_generation tool. GPT image models always return
    # base64, which is what this tool reads.
    @mcp.tool(title="Generate image", annotations=_GENERATIVE)
    async def generate_image(prompt: str, model: str = IMAGE_MODEL, size: str = "1024x1024") -> Image:
        """Generate one image with the OpenAI Images API and return it as PNG."""
        data = await _call("POST", "/v1/images/generations", {"prompt": prompt, "model": model, "size": size, "n": 1})
        first = (data.get("data") or [{}])[0]
        b64 = first.get("b64_json")
        if not b64:
            raise ToolError("Images API returned no b64_json image")
        return Image(data=base64.b64decode(b64), format="png")

    return mcp


class MCPEndpoint:
    """ASGI endpoint for `/mcp`, backed by a session manager created per app startup.

    `StreamableHTTPSessionManager.run()` may be entered only once per instance,
    but an app's lifespan can start more than once (each `with TestClient(app)`,
    for one). So `run()` builds a fresh manager every time instead of reusing the
    one `MCPServer.streamable_http_app()` would create.

    No DNS-rebinding guard (`security_settings=None`): the SDK only turns it on
    for localhost binds, and the relay serves a public hostname and authenticates
    every `/mcp` call itself through `RelayAuthMiddleware`.
    """

    def __init__(self, mcp: MCPServer) -> None:
        self.mcp = mcp
        self._manager: Optional[StreamableHTTPSessionManager] = None

    @contextlib.asynccontextmanager
    async def run(self) -> AsyncIterator[None]:
        manager = StreamableHTTPSessionManager(
            app=self.mcp._lowlevel_server,
            stateless=True,
            json_response=True,
            security_settings=None,
        )
        async with manager.run():
            self._manager = manager
            try:
                yield
            finally:
                self._manager = None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if self._manager is None:
            raise RuntimeError("MCP session manager is not running; enter MCPEndpoint.run() in the app lifespan")
        await self._manager.asgi_app(scope, receive, send)


def mount_mcp(app: FastAPI) -> MCPEndpoint:
    """Add `/mcp` to `app`. The caller must enter the returned endpoint's `run()` in its lifespan."""
    endpoint = MCPEndpoint(build_mcp_server(app))
    app.router.routes.append(Route(MCP_PATH, endpoint=endpoint, methods=["GET", "POST", "DELETE"]))
    return endpoint
