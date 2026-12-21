# tests/test_endpoint_refresh.py
"""Endpoint fixes from the 2026-12-08 route audit against openai-openapi @21ddab3.

1. /v1/responses/compact is a pass-through to OpenAI's compact endpoint. It used
   to rebuild the body as a plain /v1/responses call and relabel the reply, so
   nothing was ever compacted and several fields were silently dropped.
2. /v1/images/variations was retired upstream on 2026-05-12 (HTTP 410), so it is
   no longer served at all, nor its /v1/actions wrapper.
3. The manifest no longer lists /v1/uploads/{upload_id}, which neither the relay
   nor OpenAI serves.
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

pytestmark = pytest.mark.unit

COMPACT_URL = "https://api.openai.com/v1/responses/compact"
COMPACTION = {
    "id": "cmp_1",
    "object": "response.compaction",
    "created_at": 1,
    "output": [{"type": "compaction", "encrypted_content": "opaque"}],
    "usage": {"input_tokens": 10, "output_tokens": 2, "total_tokens": 12},
}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(settings, "RELAY_AUTH_ENABLED", False, raising=False)
    return TestClient(app)


def test_compact_calls_upstream_compact_not_responses(client: TestClient, httpx_mock) -> None:
    httpx_mock.add_response(method="POST", url=COMPACT_URL, json=COMPACTION)
    body = {
        "model": "gpt-5.5",
        "input": [{"role": "user", "content": "hi"}],
        "previous_response_id": "resp_prev",
        "prompt_cache_key": "k1",
        "service_tier": "flex",
        "safety_identifier": "user-123",
    }
    resp = client.post("/v1/responses/compact", json=body)

    assert resp.status_code == 200, resp.text
    assert resp.json()["output"][0]["type"] == "compaction"
    (sent,) = httpx_mock.get_requests()
    assert str(sent.url) == COMPACT_URL
    # Every field reaches upstream; the old adapter dropped the last four.
    assert json.loads(sent.content) == body


def test_compact_fills_default_model_when_omitted(client: TestClient, httpx_mock) -> None:
    httpx_mock.add_response(method="POST", url=COMPACT_URL, json=COMPACTION)
    client.post("/v1/responses/compact", json={"input": "hello"})
    sent = json.loads(httpx_mock.get_requests()[0].content)
    assert sent["model"] == settings.DEFAULT_MODEL
    assert sent["input"] == "hello"


def test_compact_preserves_upstream_error_status(client: TestClient, httpx_mock) -> None:
    httpx_mock.add_response(
        method="POST",
        url=COMPACT_URL,
        status_code=400,
        json={"error": {"message": "Unknown parameter: 'temperature'."}},
    )
    resp = client.post("/v1/responses/compact", json={"input": "x", "temperature": 0.2})
    assert resp.status_code == 400
    assert "temperature" in resp.json()["error"]["message"]


def test_compact_schema_is_the_compact_body_not_create_response(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()["paths"]["/v1/responses/compact"]["post"]["requestBody"]
    props = schema["content"]["application/json"]["schema"]["properties"]
    assert "previous_response_id" in props
    assert "temperature" not in props, "compact does not take sampling params"


def test_image_variations_removed(client: TestClient) -> None:
    actions = client.get("/openapi.actions.json").json()["paths"]
    assert not [p for p in actions if "variations" in p], "retired upstream; do not point ChatGPT at it"
    served = client.get("/openapi.json").json()["paths"]
    assert not [p for p in served if "variations" in p], "retired upstream (HTTP 410); must not be served"
    # Edits and generations are the replacement and must survive the removal.
    assert "/v1/images/edits" in served
    assert "/v1/images/generations" in served
    assert "/v1/actions/images/edits" in served
    assert client.post("/v1/images/variations", json={}).status_code == 404


def test_manifest_lists_only_served_paths(client: TestClient) -> None:
    served = set(client.get("/openapi.json").json()["paths"])
    manifest = client.get("/v1/manifest").json()
    endpoints = manifest.get("endpoints") or manifest.get("data", {}).get("endpoints") or {}
    listed = {p for paths in endpoints.values() for p in paths}
    assert listed, "manifest exposes no endpoint groups"
    assert listed <= served, f"manifest lists unserved paths: {sorted(listed - served)}"
