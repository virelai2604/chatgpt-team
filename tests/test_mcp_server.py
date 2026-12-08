# tests/test_mcp_server.py
"""The /mcp endpoint: the replacement for the Custom GPT Actions path.

Custom GPTs retire on 2026-12-11 and their Actions do not migrate to plugins,
so ChatGPT reaches the relay through this MCP server instead. These tests pin:
the tool list and its safety annotations, relay-key auth, and that tools go
through the relay's own routes (one forwarding path) to the right upstream URL.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import create_app

pytestmark = pytest.mark.unit

KEY = "mcp-unit-test-key"
PROTO = "2025-11-25"
EXPECTED_TOOLS = {
    "relay_health",
    "list_models",
    "search",
    "fetch",
    "create_response",
    "create_embedding",
    "generate_image",
}


def _headers(auth: bool = True) -> Dict[str, str]:
    h = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
        "MCP-Protocol-Version": PROTO,
    }
    if auth:
        h["Authorization"] = f"Bearer {KEY}"
    return h


def _rpc(client: TestClient, method: str, params: Dict[str, Any] | None = None, auth: bool = True):
    body: Dict[str, Any] = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    return client.post("/mcp", json=body, headers=_headers(auth))


def _call_tool(client: TestClient, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    resp = _rpc(client, "tools/call", {"name": name, "arguments": arguments})
    assert resp.status_code == 200, resp.text
    return resp.json()["result"]


def _payload(result: Dict[str, Any]) -> Dict[str, Any]:
    """The tool's returned dict. The SDK wraps a `Dict` return as {"result": ...}."""
    return json.loads(result["content"][0]["text"])


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(settings, "RELAY_AUTH_ENABLED", True, raising=False)
    monkeypatch.setattr(settings, "RELAY_KEY", KEY, raising=False)
    monkeypatch.delenv("BIFL_VECTOR_STORE_ID", raising=False)
    # `with` runs the lifespan, which starts the MCP session manager.
    with TestClient(create_app()) as c:
        yield c


def test_initialize_and_list_tools(client: TestClient) -> None:
    init = _rpc(
        client,
        "initialize",
        {"protocolVersion": PROTO, "capabilities": {}, "clientInfo": {"name": "pytest", "version": "1"}},
    )
    assert init.status_code == 200, init.text
    assert init.json()["result"]["serverInfo"]["name"] == "chatgpt-team-relay"

    listed = _rpc(client, "tools/list")
    assert listed.status_code == 200, listed.text
    tools = {t["name"]: t for t in listed.json()["result"]["tools"]}
    assert set(tools) == EXPECTED_TOOLS


def test_every_tool_declares_safety_annotations(client: TestClient) -> None:
    """Plugin review requires readOnly/destructive hints on each tool. None of ours write."""
    tools = _rpc(client, "tools/list").json()["result"]["tools"]
    for tool in tools:
        ann = tool.get("annotations") or {}
        assert ann.get("readOnlyHint") is True, tool["name"]
        assert ann.get("destructiveHint") is False, tool["name"]


def test_deprecated_endpoints_are_not_offered(client: TestClient) -> None:
    """Image variations and Sora video are deprecated upstream; MCP must not advertise them."""
    names = " ".join(t["name"] for t in _rpc(client, "tools/list").json()["result"]["tools"])
    assert "variation" not in names
    assert "video" not in names


def test_mcp_requires_relay_key(client: TestClient) -> None:
    resp = _rpc(client, "tools/list", auth=False)
    assert resp.status_code == 401


def test_mcp_rejects_wrong_relay_key(client: TestClient) -> None:
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    headers = {**_headers(auth=False), "Authorization": "Bearer wrong"}
    assert client.post("/mcp", json=body, headers=headers).status_code == 401


def test_relay_health_tool_goes_through_relay_route(client: TestClient) -> None:
    result = _call_tool(client, "relay_health", {})
    assert not result.get("isError")
    payload = _payload(result)
    assert payload["status"] == "ok"


def test_search_without_vector_store_returns_note_not_error(client: TestClient) -> None:
    result = _call_tool(client, "search", {"query": "warranty"})
    assert not result.get("isError")
    payload = _payload(result)
    assert payload["results"] == []
    assert "BIFL_VECTOR_STORE_ID" in payload["note"]


def test_create_response_forwards_to_upstream_responses(client: TestClient, httpx_mock) -> None:
    httpx_mock.add_response(
        method="POST",
        url="https://api.openai.com/v1/responses",
        json={
            "id": "resp_1",
            "object": "response",
            "model": "gpt-5.5",
            "status": "completed",
            "output": [
                {"type": "message", "content": [{"type": "output_text", "text": "pong"}]},
            ],
            "usage": {"input_tokens": 3, "output_tokens": 1, "total_tokens": 4},
        },
    )
    result = _call_tool(client, "create_response", {"input": "ping"})
    assert not result.get("isError"), result
    payload = _payload(result)
    assert payload["text"] == "pong"

    sent = json.loads(httpx_mock.get_requests()[0].content)
    assert sent["input"] == "ping"
    assert sent["store"] is False
    assert sent["model"] == settings.DEFAULT_MODEL


def test_upstream_error_becomes_tool_error(client: TestClient, httpx_mock) -> None:
    httpx_mock.add_response(
        method="POST",
        url="https://api.openai.com/v1/embeddings",
        status_code=400,
        json={"error": {"message": "bad model", "type": "invalid_request_error"}},
    )
    result = _call_tool(client, "create_embedding", {"input": "x", "model": "nope"})
    assert result.get("isError") is True
    assert "400" in result["content"][0]["text"]


def test_embeddings_route_preserves_upstream_error_status(client: TestClient, httpx_mock) -> None:
    """Regression: /v1/embeddings used to return upstream 4xx bodies with HTTP 200."""
    httpx_mock.add_response(
        method="POST",
        url="https://api.openai.com/v1/embeddings",
        status_code=404,
        json={"error": {"message": "model not found"}},
    )
    resp = client.post(
        "/v1/embeddings",
        json={"input": "x", "model": "nope"},
        headers={"Authorization": f"Bearer {KEY}"},
    )
    assert resp.status_code == 404
    assert resp.json()["error"]["message"] == "model not found"


def test_generate_image_defaults_to_a_live_model(client: TestClient, httpx_mock) -> None:
    """Regression: the default was gpt-image-1, shut down 2026-10-23, so every call failed."""
    import base64

    png = base64.b64encode(b"\x89PNG\r\n\x1a\nfake").decode()
    httpx_mock.add_response(
        method="POST",
        url="https://api.openai.com/v1/images/generations",
        json={"created": 1, "data": [{"b64_json": png}]},
    )
    result = _call_tool(client, "generate_image", {"prompt": "a lamp"})
    assert not result.get("isError"), result
    assert result["content"][0]["type"] == "image"

    sent = json.loads(httpx_mock.get_requests()[0].content)
    assert sent["model"] == "gpt-image-2.6-sunburst"
    assert sent["model"] != "gpt-image-1"
