"""R130 upstream header + pre-response stream error regressions; bounded mocks only."""
from __future__ import annotations

import importlib
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from fastapi import HTTPException, Request

fwd = importlib.import_module("app.api.forward_openai")


def _fixture_settings():
    return SimpleNamespace(
        OPENAI_API_KEY="fixture_upstream",
        OPENAI_ORGANIZATION="fixture_org",
        OPENAI_PROJECT="fixture_project",
        UPSTREAM_BASE_URL="https://example.invalid/v1",
        timeout_seconds=2,
    )


def _request(stream=True):
    async def receive():
        return {
            "type": "http.request",
            "body": json.dumps({"model": "fixture", "stream": stream, "store": False}).encode(),
            "more_body": False,
        }

    return Request({
        "type": "http",
        "method": "POST",
        "scheme": "https",
        "path": "/v1/responses",
        "root_path": "",
        "query_string": b"",
        "headers": [
            (b"content-type", b"application/json"),
            (b"x-relay-key", b"fixture_relay"),
            (b"openai-project", b"client_project"),
            (b"openai-organization", b"client_org"),
        ],
        "server": ("relay.example.invalid", 443),
    }, receive)


class TestR130HeaderBoundaries(unittest.TestCase):
    def test_configured_routing_canonical_case(self):
        with patch.object(fwd, "get_settings", return_value=_fixture_settings()):
            out = httpx.Headers(fwd.build_outbound_headers({
                "OpenAI-Organization": "client_org",
                "OpenAI-Project": "client_project",
                "Authorization": "Bearer fixture_relay",
                "X-Relay-Key": "fixture_relay",
            }, path_hint="/v1/responses"))
        self.assertEqual(out.get_list("OpenAI-Organization"), ["fixture_org"])
        self.assertEqual(out.get_list("OpenAI-Project"), ["fixture_project"])
        self.assertEqual(out["Authorization"], "Bearer fixture_upstream")
        self.assertNotIn("X-Relay-Key", out)

    def test_configured_routing_mixed_case(self):
        with patch.object(fwd, "get_settings", return_value=_fixture_settings()):
            out = httpx.Headers(fwd.build_outbound_headers({
                "openai-organization": "client_org",
                "oPeNaI-pRoJeCt": "client_project",
                "OPENAI-ORGANIZATION": "duplicate_client_org",
                "OpenAI-Project": "duplicate_client_project",
                "x-ReLaY-kEy": "fixture_relay",
                "X-Request-ID": "fixture_request",
            }, path_hint="/v1/responses"))
        self.assertEqual(out.get_list("OpenAI-Organization"), ["fixture_org"])
        self.assertEqual(out.get_list("OpenAI-Project"), ["fixture_project"])
        self.assertNotIn("X-Relay-Key", out)
        self.assertEqual(out["X-Request-ID"], "fixture_request")

    def test_unconfigured_routing_uses_upstream_key_scope(self):
        config = _fixture_settings()
        config.OPENAI_ORGANIZATION = None
        config.OPENAI_PROJECT = None
        with patch.object(fwd, "get_settings", return_value=config):
            out = httpx.Headers(fwd.build_outbound_headers({
                "OPENAI-ORGANIZATION": "client_org", "openai-project": "client_project",
            }, path_hint="/v1/responses"))
        self.assertNotIn("OpenAI-Organization", out)
        self.assertNotIn("OpenAI-Project", out)
        self.assertEqual(out["Authorization"], "Bearer fixture_upstream")


class TestR130StreamingBoundaries(unittest.IsolatedAsyncioTestCase):
    async def _stream(self, method, transport):
        with patch.object(fwd, "get_settings", return_value=_fixture_settings()):
            async with httpx.AsyncClient(transport=transport) as client:
                with patch.object(fwd, "get_async_httpx_client", return_value=client):
                    if method == "method_path":
                        response = await fwd.forward_openai_method_path(
                            "POST", "/v1/responses",
                            json_body={"model": "fixture", "stream": True, "store": False},
                            inbound_headers={"x-relay-key": "fixture_relay", "openai-project": "client_project"},
                        )
                    else:
                        response = await fwd.forward_openai_request(_request())
                    body = b"".join([chunk async for chunk in response.body_iterator])
                    return response, body

    async def _assert_failure(self, method, error_cls):
        async def upstream(request):
            raise error_cls("synthetic_transport_error", request=request)
        with self.assertRaises(HTTPException) as caught:
            await self._stream(method, httpx.MockTransport(upstream))
        self.assertEqual(caught.exception.status_code, 424)
        self.assertNotIn("synthetic_transport_error", caught.exception.detail)

    async def test_method_path_connect_error(self):
        await self._assert_failure("method_path", httpx.ConnectError)

    async def test_request_connect_error(self):
        await self._assert_failure("request", httpx.ConnectError)

    async def test_method_path_read_timeout(self):
        await self._assert_failure("method_path", httpx.ReadTimeout)

    async def test_request_read_timeout(self):
        await self._assert_failure("request", httpx.ReadTimeout)

    async def _assert_passthrough(self, method, code):
        async def upstream(request):
            self.assertEqual(request.method, "POST")
            self.assertEqual(str(request.url), "https://example.invalid/v1/responses")
            self.assertNotIn("X-Relay-Key", request.headers)
            self.assertEqual(request.headers.get_list("OpenAI-Project"), ["fixture_project"])
            self.assertEqual(request.headers.get_list("OpenAI-Organization"), ["fixture_org"])
            self.assertEqual(request.headers["Authorization"], "Bearer fixture_upstream")
            self.assertEqual(json.loads(request.content)["store"], False)
            return httpx.Response(code, content=b"data: fixture\n\n", headers={"Content-Type": "text/event-stream"})

        response, body = await self._stream(method, httpx.MockTransport(upstream))
        self.assertEqual(response.status_code, code)
        self.assertEqual(body, b"data: fixture\n\n")

    async def test_method_path_success_stream(self):
        await self._assert_passthrough("method_path", 200)

    async def test_request_success_stream(self):
        await self._assert_passthrough("request", 200)

    async def test_stream_upstream_rate_limit_status_preserved(self):
        await self._assert_passthrough("method_path", 429)
