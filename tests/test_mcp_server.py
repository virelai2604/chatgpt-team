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


def test_retired_endpoints_are_not_offered(client: TestClient) -> None:
    """Image variations and Sora video are shut down upstream; MCP must not offer them."""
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



# B-008: mocked, configured-store MCP search; no production vector store.
B008_STORE = "vs_b008_mock_only"
B008_URL = f"https://api.openai.com/v1/vector_stores/{B008_STORE}/search"


def _b008_mock_search(monkeypatch, httpx_mock, data):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", B008_STORE)
    httpx_mock.add_response(method="POST", url=B008_URL, json={"data": data})


def _b008_request_limit(httpx_mock, expected):
    requests = httpx_mock.get_requests()
    assert len(requests) == 1
    sent = json.loads(requests[0].content)
    assert sent["max_num_results"] == expected, "B008 expected raw overfetch limit 20"
    assert sent["query"] == "b008-probe"


def test_b008_search_unique_contract(client, monkeypatch, httpx_mock):
    _b008_mock_search(monkeypatch, httpx_mock, [
        {"file_id": "file-A", "filename": "First", "score": 0.9},
        {"file_id": "file-B", "filename": "", "score": 0.8},
        {"file_id": "file-A", "filename": "Later", "score": 0.7},
        {"file_id": None, "score": 0.6},
        {"file_id": "", "score": 0.5},
        {"file_id": 123, "score": 0.4},
        {"file_id": " ", "score": 0.3},
    ])
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert not result.get("isError"), result
    _b008_request_limit(httpx_mock, 20)
    assert _payload(result) == {"results": [
        {"id": "file-A", "title": "First", "url": "https://ai.lafiel.me/v1/bifl/fetch#file-A"},
        {"id": "file-B", "title": "file-B", "url": "https://ai.lafiel.me/v1/bifl/fetch#file-B"},
    ]}


def test_b008_search_cap_and_order(client, monkeypatch, httpx_mock):
    data = [{"file_id": "file-0"}] * 8 + [
        {"file_id": f"file-{i}", "score": 0.8} for i in range(1, 13)
    ]
    _b008_mock_search(monkeypatch, httpx_mock, data)
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert not result.get("isError"), result
    _b008_request_limit(httpx_mock, 20)
    hits = _payload(result)["results"]
    assert [hit["id"] for hit in hits] == [f"file-{i}" for i in range(10)]
    assert all(set(hit) == {"id", "title", "url"} for hit in hits)


def test_b008_search_empty_configured_store(client, monkeypatch, httpx_mock):
    _b008_mock_search(monkeypatch, httpx_mock, [])
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert not result.get("isError"), result
    _b008_request_limit(httpx_mock, 20)
    assert _payload(result) == {"results": []}


def test_b008_rest_search_unchanged(client, monkeypatch, httpx_mock):
    data = [
        {"file_id": "file-A", "filename": "A", "score": 0.9, "content": [{"type": "text", "text": "one"}]},
        {"file_id": "file-A", "filename": "A", "score": 0.7, "content": [{"type": "text", "text": "two"}]},
    ]
    _b008_mock_search(monkeypatch, httpx_mock, data)
    response = client.post(
        "/v1/bifl/search", json={"query": "b008-probe", "limit": 10},
        headers={"Authorization": f"Bearer {KEY}"},
    )
    assert response.status_code == 200, response.text
    _b008_request_limit(httpx_mock, 10)
    assert response.json()["results"] == data


def test_b008_search_upstream_error(client, monkeypatch, httpx_mock):
    import httpx

    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", B008_STORE)
    httpx_mock.add_exception(httpx.ConnectError("simulated failure"), method="POST", url=B008_URL)
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert result.get("isError") is True
    assert "502" in result["content"][0]["text"]
    _b008_request_limit(httpx_mock, 20)


def test_r116_model_inventory_live_mock(client, monkeypatch, httpx_mock):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    monkeypatch.delenv("RELAY_MODELS_TEST_FIXTURE", raising=False)
    httpx_mock.add_response(method="GET", url="https://api.openai.com/v1/models",
                            json={"object": "list", "data": [{"id": "model-B"}, {"id": "model-A"}, {"id": "model-B"}]})
    result = _call_tool(client, "list_models", {})
    assert not result.get("isError"), result
    assert _payload(result) == {"models": ["model-A", "model-B"], "count": 2}


@pytest.mark.parametrize("status", [401, 403, 429, 500])
def test_r116_model_inventory_error(client, monkeypatch, httpx_mock, status):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    monkeypatch.delenv("RELAY_MODELS_TEST_FIXTURE", raising=False)
    httpx_mock.add_response(method="GET", url="https://api.openai.com/v1/models", status_code=status,
                            json={"error": {"message": "fixture upstream error"}})
    result = _call_tool(client, "list_models", {})
    assert result.get("isError") is True
    assert str(status) in result["content"][0]["text"]


def test_r116_missing_model_not_fabricated(client, monkeypatch, httpx_mock):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    monkeypatch.delenv("RELAY_MODELS_TEST_FIXTURE", raising=False)
    httpx_mock.add_response(method="GET", url="https://api.openai.com/v1/models/no-such-model",
                            status_code=404, json={"error": {"message": "not found"}})
    response = client.get("/v1/models/no-such-model", headers={"Authorization": f"Bearer {KEY}"})
    assert response.status_code == 404


@pytest.mark.parametrize("path", ["/v1/uploads", "/v1/uploads/upload-test/complete", "/v1/uploads/upload-test/cancel"])
def test_r116_upload_header_removed(client, monkeypatch, httpx_mock, path):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    monkeypatch.setenv("OPENAI_ASSISTANTS_BETA", "assistants=v2")
    httpx_mock.add_response(method="POST", url="https://api.openai.com" + path, json={"object": "upload"})
    response = client.post(path, json={}, headers={"Authorization": f"Bearer {KEY}", "OpenAI-Beta": "assistants=v2"})
    assert response.status_code == 200
    sent = httpx_mock.get_requests()[0]
    assert "openai-beta" not in sent.headers
    assert sent.headers["authorization"] == "Bearer dummy-tests-api-key"


def test_r116_upload_multipart_preserved(client, monkeypatch, httpx_mock):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    path = "/v1/uploads/upload-test/parts"
    httpx_mock.add_response(method="POST", url="https://api.openai.com" + path, json={"object": "upload.part"})
    response = client.post(path, files={"data": ("sample.txt", b"fixture-content", "text/plain")},
                           headers={"Authorization": f"Bearer {KEY}", "OpenAI-Beta": "assistants=v2"})
    assert response.status_code == 200
    sent = httpx_mock.get_requests()[0]
    assert "openai-beta" not in sent.headers
    assert "boundary=" in sent.headers["content-type"]
    assert b"fixture-content" in sent.content


def test_r116_actions_upload_multipart_boundary(client, monkeypatch, httpx_mock):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "dummy-tests-api-key")
    httpx_mock.add_response(method="POST", url="https://api.openai.com/v1/uploads/up/parts",
                            json={"object": "upload.part"})
    response = client.post("/v1/actions/uploads/up/parts",
                           json={"filename": "x.txt", "mime_type": "text/plain", "data_base64": "Zml4dHVyZS1jb250ZW50"},
                           headers={"Authorization": f"Bearer {KEY}", "OpenAI-Beta": "assistants=v2"})
    assert response.status_code == 200
    sent = httpx_mock.get_requests()[0]
    assert "boundary=" in sent.headers["content-type"]
    assert b"fixture-content" in sent.content
    assert "openai-beta" not in sent.headers


def test_r117_system_info_no_retired_setting(client, monkeypatch):
    monkeypatch.setenv("OPENAI_ASSISTANTS_BETA", "assistants=v2")
    monkeypatch.setenv("OPENAI_REALTIME_BETA", "realtime=v1")
    response = client.get("/actions/system/info", headers={"Authorization": f"Bearer {KEY}"})
    assert response.status_code == 200
    assert "openai_assistants_beta" not in response.json()
    assert response.json()["default_model"] == settings.DEFAULT_MODEL


def test_r117_no_realtime_proxy_registered(client):
    schema = client.get("/openapi.json", headers={"Authorization": f"Bearer {KEY}"}).json()
    assert not any(path.startswith("/v1/realtime") for path in schema["paths"])

@pytest.mark.parametrize("row", [None, "malformed", 123, []])
def test_r114_search_skips_malformed_rows(client, monkeypatch, httpx_mock, row):
    _b008_mock_search(monkeypatch, httpx_mock, [row, {"file_id": "file-valid"}])
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert not result.get("isError"), result
    assert [x["id"] for x in _payload(result)["results"]] == ["file-valid"]
    _b008_request_limit(httpx_mock, 20)


@pytest.mark.parametrize("status", [401, 403, 429, 500, 503])
def test_r114_search_upstream_status(client, monkeypatch, httpx_mock, status):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", B008_STORE)
    httpx_mock.add_response(method="POST", url=B008_URL, status_code=status,
                            json={"error": {"message": "private fixture"}})
    response = client.post("/v1/bifl/search", json={"query": "b008-probe"},
                           headers={"Authorization": f"Bearer {KEY}"})
    assert response.status_code == 502
    assert "private fixture" not in response.text


@pytest.mark.parametrize("body", [[], {"data": {}}, {"data": None}, {"unexpected": []}])
def test_r114_search_invalid_shape(client, monkeypatch, httpx_mock, body):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", B008_STORE)
    httpx_mock.add_response(method="POST", url=B008_URL, json=body)
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert result.get("isError") is True
    assert "502" in result["content"][0]["text"]


def test_r114_search_invalid_json(client, monkeypatch, httpx_mock):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", B008_STORE)
    httpx_mock.add_response(method="POST", url=B008_URL, content=b"<html>bad</html>")
    result = _call_tool(client, "search", {"query": "b008-probe"})
    assert result.get("isError") is True
    assert "502" in result["content"][0]["text"]



@pytest.mark.parametrize("status,content", [
    (200, {"data": [{"type": "text", "text": "fixture one"}, {"type": "text", "text": "fixture two"}]}),
    (302, {"data": []}),
    (429, {"error": {"message": "fixture-private"}}),
    (200, None),
    (200, {"data": "fixture-private"}),
    (200, {"data": [None]}),
    (200, {"data": [{"type": "text", "text": 1}]}),
])
def test_r128_mcp_fetch_content_guard(client, monkeypatch, httpx_mock, status, content):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", "vs-fixture")
    httpx_mock.add_response(method="GET", url="https://api.openai.com/v1/files/file-A",
                            json={"id": "file-A", "object": "file", "filename": "fixture.txt"})
    target = "https://api.openai.com/v1/vector_stores/vs-fixture/files/file-A/content"
    if content is None:
        httpx_mock.add_response(method="GET", url=target, status_code=status, text="fixture-private")
    else:
        httpx_mock.add_response(method="GET", url=target, status_code=status, json=content)
    result = _call_tool(client, "fetch", {"id": "file-A"})
    if status == 200 and isinstance(content, dict) and content.get("data") == [
        {"type": "text", "text": "fixture one"}, {"type": "text", "text": "fixture two"}
    ]:
        assert not result.get("isError"), result
        assert _payload(result)["text"] == "fixture one\nfixture two"
    else:
        assert result.get("isError") is True
        assert "fixture-private" not in result["content"][0]["text"]


@pytest.mark.parametrize("body", [
    '{"data":[],"data":[{"type":"text","text":"fixture-private"}]}',
    '{"data":[{"type":"text","text":"private-one","text":"fixture-private"}]}',
])
def test_r182_duplicate_content(client, monkeypatch, httpx_mock, body):
    monkeypatch.setenv("BIFL_VECTOR_STORE_ID", "vs-fixture")
    httpx_mock.add_response(method="GET", url="https://api.openai.com/v1/files/file-A",
                            json={"id": "file-A", "object": "file", "filename": "fixture.txt"})
    httpx_mock.add_response(method="GET",
                            url="https://api.openai.com/v1/vector_stores/vs-fixture/files/file-A/content",
                            status_code=200, content=body.encode())
    result = _call_tool(client, "fetch", {"id": "file-A"})
    assert result.get("isError") is True
    assert "fixture-private" not in result["content"][0]["text"]
