# tests/test_actions_request_bodies.py
"""Every Actions-exposed write operation must declare a request body.

Why this exists
---------------
The relay's write routes read the raw request body rather than declaring a
pydantic model, because it is a transparent proxy. That left nine operations in
`/openapi.actions.json` with no `requestBody` at all — including
`POST /v1/responses`, the endpoint `ai-plugin.json` tells models to prefer.

ChatGPT Actions builds the request from the schema. An operation with no
declared body gets called with no body, so those calls could only ever fail
upstream with a missing-parameter error, and nothing in the relay would show
why.

Schemas now come from `app/api/action_schemas.py`, derived from OpenAI's own
`api_reference/openapi.transformed.yml`. These tests pin that every write op
either declares a body or is one of the genuinely body-less cancel endpoints.
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.main import app

pytestmark = pytest.mark.unit

# POST endpoints that legitimately take no body: they act on the resource named
# in the path and have nothing else to say.
BODYLESS = {
    "POST /v1/actions/uploads/{upload_id}/cancel",
    "POST /v1/responses/{response_id}/cancel",
}


def _actions_doc() -> dict:
    with TestClient(app, base_url="https://ai.lafiel.me") as client:
        return client.get("/openapi.actions.json").json()


def _write_ops(doc: dict) -> list[tuple[str, dict]]:
    out = []
    for path, ops in doc.get("paths", {}).items():
        for method, op in ops.items():
            if method.lower() in {"post", "put", "patch"}:
                out.append((f"{method.upper()} {path}", op))
    return out


def test_every_actions_write_op_declares_a_request_body() -> None:
    ops = _write_ops(_actions_doc())
    assert ops, "Actions document exposes no write operations — did the filter break?"

    missing = sorted(name for name, op in ops if "requestBody" not in op and name not in BODYLESS)
    assert not missing, (
        "these operations are advertised to ChatGPT with no request body schema, "
        f"so the model cannot construct a call: {missing}"
    )


def test_the_primary_chat_endpoint_documents_model_and_input() -> None:
    """ai-plugin.json points models at /v1/responses; it must be callable."""
    doc = _actions_doc()
    schema = doc["paths"]["/v1/responses"]["post"]["requestBody"]["content"]["application/json"]["schema"]
    props = schema.get("properties", {})

    for field in ("model", "input"):
        assert field in props, f"/v1/responses must document `{field}` or the model cannot send one"

    # The relay does not validate bodies, so the schema must not imply it does.
    assert schema.get("additionalProperties") is True, (
        "the relay forwards unknown parameters untouched; the schema must say so, "
        "or callers will drop parameters OpenAI actually supports"
    )


def test_required_fields_match_the_official_spec() -> None:
    """`required` is load-bearing: it is what stops the model omitting a field."""
    doc = _actions_doc()

    embeddings = doc["paths"]["/v1/embeddings"]["post"]["requestBody"]["content"]["application/json"]["schema"]
    assert set(embeddings["required"]) == {"model", "input"}, "per CreateEmbeddingRequest"

    images = doc["paths"]["/v1/images/generations"]["post"]["requestBody"]["content"]["application/json"]["schema"]
    assert images["required"] == ["prompt"], "per CreateImageRequest"


def test_actions_document_stays_small_enough_to_import() -> None:
    """Inlining the upstream schemas verbatim would have made this unusable.

    Resolving CreateResponse's $ref graph pulls in 203 component schemas, ~141 KB
    for one operation. ChatGPT parses the whole document on import, so the
    compact hand-derived subsets are the point, not a shortcut.
    """
    size_kb = len(json.dumps(_actions_doc())) / 1024
    assert size_kb < 100, f"Actions document has grown to {size_kb:.0f} KB — did a full schema get inlined?"


def test_sora_video_surface_is_gone() -> None:
    """The Sora video surface was removed entirely, as realtime was.

    openai/openai-openapi@84a02f9 (2026-12-21) attaches this to every `sora-2*`
    model: "The Videos API and Sora models shut down on September 24, 2026."
    Every `/v1/videos*` call could therefore only fail upstream, so the routes,
    the `/v1/videos/generations` alias, the `/v1/actions/videos*` wrappers and
    the `/v1/proxy` allowlist entries were deleted rather than kept as
    deprecated. Revive them only if OpenAI reopens the API.
    """
    with TestClient(app) as client:
        served = sorted(p for p in client.get("/openapi.json").json()["paths"] if "video" in p)
    assert not served, f"video routes should be gone but are still served: {served}"

    # /v1/proxy must not reach them either, or the removal is only cosmetic.
    from app.routes.proxy import _is_allowlisted

    for method, path in [("GET", "/v1/videos"), ("GET", "/v1/videos/v_1"), ("DELETE", "/v1/videos/v_1")]:
        assert not _is_allowlisted(method, path), f"/v1/proxy still allows {method} {path}"

    advertised = sorted(p for p in _actions_doc().get("paths", {}) if "video" in p)
    assert not advertised, f"video paths are advertised to ChatGPT: {advertised}"


def test_realtime_surface_is_gone() -> None:
    """The realtime surface was removed entirely, not merely unadvertised.

    Realtime was deleted outright, on three independent grounds:

    1. `POST /v1/realtime/sessions` returned 404 from OpenAI. Verified live on
       2026-08-14 through the integration-live job:
           Realtime session upstream error: status=404
           url=https://api.openai.com/v1/realtime/sessions
    2. OpenAI's own SDK dropped it. `openai-python/src/openai/resources/realtime/`
       ships `calls.py`, `client_secrets.py` and `realtime.py` -- no `sessions.py`.
       The endpoint survives only as a stale entry in the published OpenAPI YAML,
       which is why the spec and the running service disagreed.
    3. The WebSocket proxy was never the supported shape. OpenAI's own browser
       demo has the server mint a token via `/v1/realtime/.../client_secrets` and
       the browser connect *directly* over WebRTC -- no server-side proxy hop.

    If realtime is ever wanted again, the answer is a `client_secrets` mint plus a
    browser WebRTC connection, not a revival of this proxy.
    """
    with TestClient(app) as client:
        served = sorted(p for p in client.get("/openapi.json").json()["paths"] if "realtime" in p)
    assert not served, f"realtime routes should be gone but are still served: {served}"

    advertised = sorted(p for p in _actions_doc().get("paths", {}) if "realtime" in p)
    assert not advertised, f"realtime paths are advertised to ChatGPT: {advertised}"
