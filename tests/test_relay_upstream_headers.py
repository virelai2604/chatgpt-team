"""Relay authentication headers must never be sent to upstream."""
from __future__ import annotations

import unittest
from unittest.mock import patch

import httpx
from fastapi import FastAPI

from app.api import forward_openai as forwarder
from app.core.config import settings
from app.middleware.relay_auth import RelayAuthMiddleware
from app.routes.responses import router


class RelayUpstreamHeadersTest(unittest.TestCase):
    def test_credential_is_removed_case_insensitively(self) -> None:
        with (patch.object(settings, "OPENAI_API_KEY", "fixture-upstream-value"),
              patch.object(settings, "OPENAI_ORGANIZATION", None),
              patch.object(settings, "OPENAI_PROJECT", None)):
            for path in (None, "/v1/responses", "/v1/files", "/v1/uploads/upload-fixture/parts"):
                for key in ("X-Relay-Key", "x-relay-key", "X-rElAy-kEy"):
                    with self.subTest(path=path, key=key):
                        out = forwarder.build_outbound_headers(
                            {key: "fixture-relay-value", "authorization": "Bearer fixture-client-value",
                             "Connection": "close", "OpenAI-Project": "proj_fixture", "Accept": "application/json"},
                            path_hint=path,
                        )
                        normalized = {k.lower(): v for k, v in out.items()}
                        self.assertNotIn("x-relay-key", normalized)
                        self.assertNotIn("connection", normalized)
                        self.assertEqual(normalized["authorization"], "Bearer fixture-upstream-value")
                        self.assertNotIn("openai-project", normalized)
                        self.assertEqual(normalized["accept"], "application/json")

    def test_upload_beta_removed_without_losing_content_type(self) -> None:
        with patch.object(settings, "OPENAI_API_KEY", "fixture-upstream-value"):
            result = forwarder.build_outbound_headers(
                {"openai-beta": "assistants=v2", "x-relay-key": "fixture-relay-value"},
                path_hint="/v1/uploads/upload-fixture/parts", content_type="multipart/form-data; boundary=fixture",
            )
        normalized = {k.lower(): v for k, v in result.items()}
        self.assertNotIn("openai-beta", normalized)
        self.assertNotIn("x-relay-key", normalized)
        self.assertEqual(normalized["content-type"], "multipart/form-data; boundary=fixture")


class RelayUpstreamReachabilityTest(unittest.IsolatedAsyncioTestCase):
    async def test_actual_auth_and_response_forwarding(self) -> None:
        local_app = FastAPI()
        local_app.add_middleware(RelayAuthMiddleware)
        local_app.include_router(router)
        upstream_requests = []

        def upstream(req: httpx.Request) -> httpx.Response:
            upstream_requests.append(req)
            return httpx.Response(200, json={"object": "response"})

        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream), trust_env=False) as mocked:
            with (patch.object(settings, "OPENAI_API_KEY", "fixture-upstream-value"),
                  patch.object(settings, "OPENAI_API_BASE", "https://fixture.invalid/v1"),
                  patch.object(settings, "RELAY_AUTH_ENABLED", True),
                  patch.object(settings, "RELAY_KEY", "fixture-relay-value"),
                  patch.object(forwarder, "get_async_httpx_client", return_value=mocked)):
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=local_app),
                                             base_url="http://fixture.local", trust_env=False) as client:
                    missing = await client.post("/v1/responses", json={"model": "gpt-6.2-sol", "input": "fixture"})
                    self.assertEqual(missing.status_code, 401)
                    self.assertEqual(len(upstream_requests), 0)
                    for header in ({"X-Relay-Key": "fixture-relay-value"},
                                   {"Authorization": "Bearer fixture-relay-value"}):
                        answer = await client.post("/v1/responses", headers=header,
                                                   json={"model": "gpt-6.2-sol", "input": "fixture"})
                        self.assertEqual(answer.status_code, 200)
                    raw = await client.get("/v1/responses/fixture", headers={"X-Relay-Key": "fixture-relay-value"})
                    self.assertEqual(raw.status_code, 200)
        self.assertEqual(len(upstream_requests), 3)
        for req in upstream_requests:
            self.assertEqual(req.url.host, "fixture.invalid")
            self.assertNotIn("x-relay-key", req.headers)
            self.assertEqual(req.headers["authorization"], "Bearer fixture-upstream-value")
