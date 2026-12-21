# tests/test_local_e2e.py
from __future__ import annotations


import os

import httpx
import pytest

from app.core.config import settings
from app.main import app as fastapi_app


def _skip_if_no_openai_key() -> None:
    key = (settings.OPENAI_API_KEY or "").strip()
    normalized = key.lower()
    if not key or normalized == "dummy" or normalized.startswith("dummy"):
        pytest.skip("OPENAI_API_KEY is not set; skipping upstream-dependent local E2E tests.")


@pytest.mark.asyncio
@pytest.mark.integration
async def test_health_endpoints_ok(async_client: httpx.AsyncClient) -> None:
    paths = ["/", "/health", "/v1/health"]

    for path in paths:
        resp = await async_client.get(path)
        assert resp.status_code == 200, f"{path} returned {resp.status_code}"

        body = resp.json()
        # Top-level sanity checks
        assert body.get("object") == "health"
        assert body.get("status") == "ok"
        assert "environment" in body
        assert "default_model" in body
        assert "timestamp" in body

        # Nested structures expected by the app
        assert isinstance(body.get("relay"), dict)
        assert isinstance(body.get("openai"), dict)
        assert isinstance(body.get("meta"), dict)


@pytest.mark.asyncio
@pytest.mark.integration
async def test_responses_non_streaming_basic(async_client: httpx.AsyncClient) -> None:
    _skip_if_no_openai_key()

    payload = {
        "model": settings.DEFAULT_MODEL,
        "input": "Say hello from the local relay.",
    }

    resp = await async_client.post("/v1/responses", json=payload)
    assert resp.status_code == 200

    body = resp.json()
    assert body.get("object") == "response"
    assert isinstance(body.get("output"), list)
    assert body["output"], "output list should not be empty"

    # `output` is a heterogeneous list, not "the message at index 0". OpenAI's
    # own spec (OutputItem in api_reference/openapi.transformed.yml) unions 28
    # variants — OutputMessage, ReasoningItem, tool calls and more — so the
    # assistant message can appear at any index. Reasoning-capable models emit a
    # `reasoning` item first, which is what DEFAULT_MODEL (gpt-5.5) does today;
    # index 0 only ever held for non-reasoning models.
    messages = [item for item in body["output"] if item.get("type") == "message"]
    assert messages, (
        "no item of type 'message' in output; got types: "
        f"{[item.get('type') for item in body['output']]}"
    )
    first_msg = messages[0]
    assert first_msg.get("role") == "assistant"
    assert isinstance(first_msg.get("content"), list)
    assert first_msg["content"], "content list should not be empty"

    first_part = first_msg["content"][0]
    assert first_part.get("type") == "output_text"
    text = first_part.get("text", "")
    assert isinstance(text, str)
    assert text.strip(), "assistant text should not be empty"
    # Soft semantic check
    assert "hello" in text.lower()


@pytest.mark.asyncio
@pytest.mark.integration
async def test_responses_streaming_sse_basic(async_client: httpx.AsyncClient) -> None:
    """
    Verify that the relay streams SSE events in the same shape as api.openai.com.

    We do not fully parse every event; we just assert that:
      - The HTTP status is 200
      - The SSE stream includes at least one `response.output_text.delta`
      - The SSE stream ends with `response.completed`
    """
    _skip_if_no_openai_key()

    payload = {
        "model": settings.DEFAULT_MODEL,
        "input": "Stream a short message.",
        "stream": True,
    }

    async with async_client.stream("POST", "/v1/responses", json=payload) as resp:
        assert resp.status_code == 200

        chunks: list[str] = []
        async for text_chunk in resp.aiter_text():
            chunks.append(text_chunk)

    stream_text = "".join(chunks)
    # Basic SSE framing guarantees lines starting with "event: ..."
    assert "event: response.output_text.delta" in stream_text
    assert "event: response.completed" in stream_text
    # There should also be at least one "data: " line
    assert "data:" in stream_text


@pytest.mark.asyncio
@pytest.mark.integration
async def test_embeddings_basic(async_client: httpx.AsyncClient) -> None:
    """
    Simple check that the relay can forward /v1/embeddings and the shape matches
    OpenAI's embeddings API.
    """
    _skip_if_no_openai_key()

    payload = {
        "model": "text-embedding-3-small",
        "input": "Testing embeddings via the local relay.",
    }

    resp = await async_client.post("/v1/embeddings", json=payload)
    assert resp.status_code == 200

    body = resp.json()
    # OpenAI embeddings responses are {"object": "list", "data": [...], ...}
    assert body.get("object") == "list"
    assert isinstance(body.get("data"), list)
    assert body["data"], "embeddings data list should not be empty"

    first_item = body["data"][0]
    assert "embedding" in first_item
    embedding = first_item["embedding"]
    assert isinstance(embedding, list)
    assert embedding, "embedding vector should not be empty"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_models_list_basic(async_client: httpx.AsyncClient) -> None:
    """
    Basic sanity check on /v1/models list endpoint.
    """
    resp = await async_client.get("/v1/models")
    assert resp.status_code == 200

    body = resp.json()
    assert body.get("object") == "list"
    assert isinstance(body.get("data"), list)

    # There should be at least one model with an "id"
    assert body["data"], "models list should not be empty"
    assert any(isinstance(m, dict) and "id" in m for m in body["data"])
    if os.getenv("RELAY_MODELS_TEST_FIXTURE") == "1":
        assert body.get("source") == "test_fixture"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_models_retrieve_default_model(async_client: httpx.AsyncClient) -> None:
    """
    Retrieve settings.DEFAULT_MODEL via /v1/models/{id} and check the shape.
    """
    model_id = settings.DEFAULT_MODEL

    resp = await async_client.get(f"/v1/models/{model_id}")
    assert resp.status_code == 200

    body = resp.json()
    assert body.get("object") == "model"
    assert body.get("id") == model_id
    if os.getenv("RELAY_MODELS_TEST_FIXTURE") == "1":
        assert body.get("source") == "test_fixture"
    # Optional extra checks if upstream includes them
    # e.g. "created", "owned_by", etc. - but we do not require them here


@pytest.mark.asyncio
@pytest.mark.integration
async def test_responses_compact_basic(async_client: httpx.AsyncClient) -> None:
    _skip_if_no_openai_key()

    payload = {
        "model": settings.DEFAULT_MODEL,
        "input": [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi"},
        ],
    }

    resp = await async_client.post("/v1/responses/compact", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["object"] == "response.compaction"


@pytest.mark.asyncio
@pytest.mark.integration
async def test_tools_manifest_has_responses_endpoints(async_client: httpx.AsyncClient) -> None:
    resp = await async_client.get("/manifest")
    assert resp.status_code == 200
    data = resp.json()
    assert "/v1/responses" in data["endpoints"]["responses"]
    assert "/v1/responses/compact" in data["endpoints"]["responses_compact"]


def _registered_paths() -> set[str]:
    """
    Return the set of registered paths from the generated OpenAPI schema.

    We introspect ``app.openapi()["paths"]`` rather than iterating
    ``app.routes`` because newer FastAPI versions (>=0.135) keep included
    routers as nested router objects instead of flattening their routes onto
    ``app.routes``. The OpenAPI schema is the source of truth for what
    ChatGPT Actions actually sees, so it is the correct thing to assert on.
    """
    return set(fastapi_app.openapi().get("paths", {}))


@pytest.mark.asyncio
async def test_actions_images_routes_registered() -> None:
    paths = _registered_paths()
    assert "/v1/actions/images/edits" in paths
    # Retired upstream on 2026-05-12 (HTTP 410); removed from the relay.
    assert "/v1/actions/images/variations" not in paths


@pytest.mark.asyncio
async def test_actions_uploads_routes_registered() -> None:
    paths = _registered_paths()
    assert "/v1/actions/uploads" in paths
    assert "/v1/actions/uploads/{upload_id}/parts" in paths
    assert "/v1/actions/uploads/{upload_id}/complete" in paths
    assert "/v1/actions/uploads/{upload_id}/cancel" in paths
    # Videos API shut down on 2026-09-24; removed from the relay.
    assert "/v1/actions/videos" not in paths
    assert "/v1/responses:stream" in paths


@pytest.mark.asyncio
@pytest.mark.integration
async def test_actions_images_endpoints_callable(async_client: httpx.AsyncClient) -> None:
    for path in ("/v1/actions/images/edits",):
        resp = await async_client.post(path, json={})
        assert resp.status_code == 400
        assert "Missing image input" in resp.text

@pytest.mark.parametrize(
    ("flag", "mode", "environment", "key", "expected"),
    [
        ("1", "test", "test", "", True),
        ("1", "test", "test", "dummy-tests-api-key", True),
        ("0", "test", "test", "", False),
        ("1", "production", "test", "", False),
        ("1", "test", "production", "", False),
        ("1", "test", "test", "nonfixture-key", False),
    ],
)
def test_r118_models_fixture_isolated(monkeypatch, flag, mode, environment, key, expected):
    from app.routes.models import _test_fixture_enabled

    monkeypatch.setenv("RELAY_MODELS_TEST_FIXTURE", flag)
    monkeypatch.setattr(settings, "APP_MODE", mode)
    monkeypatch.setattr(settings, "ENVIRONMENT", environment)
    monkeypatch.setattr(settings, "OPENAI_API_KEY", key)
    assert _test_fixture_enabled() is expected
