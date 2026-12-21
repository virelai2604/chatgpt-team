"""Canonical input-token counting must use the existing authenticated forwarder."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

import httpx
from fastapi import FastAPI

from app.api import forward_openai as forwarder
from app.core.config import settings
from app.middleware.relay_auth import RelayAuthMiddleware
from app.routes.proxy import router as proxy_router
from app.routes.responses import router as responses_router


class InputTokenRouteTest(unittest.IsolatedAsyncioTestCase):
    async def test_canonical_and_proxy_count_preserve_payload_and_auth(self) -> None:
        local = FastAPI()
        local.add_middleware(RelayAuthMiddleware)
        local.include_router(responses_router)
        local.include_router(proxy_router)
        calls: list[httpx.Request] = []
        payload = {"model": "fixture-model", "input": "synthetic count"}

        def upstream(request: httpx.Request) -> httpx.Response:
            calls.append(request)
            self.assertEqual(request.url.host, "fixture.invalid")
            self.assertEqual(request.headers["authorization"], "Bearer fixture-upstream-value")
            self.assertNotIn("x-relay-key", request.headers)
            if request.url.path == "/v1/responses/fixture-response":
                self.assertEqual(request.method, "GET")
                return httpx.Response(200, json={"id": "fixture-response"})
            self.assertEqual(request.url.path, "/v1/responses/input_tokens")
            self.assertEqual(request.method, "POST")
            body = json.loads(request.content)
            if body["input"] == "synthetic invalid":
                return httpx.Response(400, json={"error": {"message": "synthetic error"}})
            self.assertEqual(body, payload)
            return httpx.Response(200, json={"input_tokens": 3})

        headers = {"X-Relay-Key": "fixture-relay-value"}
        async with httpx.AsyncClient(transport=httpx.MockTransport(upstream), trust_env=False) as mocked:
            with (
                patch.object(settings, "OPENAI_API_KEY", "fixture-upstream-value"),
                patch.object(settings, "OPENAI_API_BASE", "https://fixture.invalid/v1"),
                patch.object(settings, "RELAY_AUTH_ENABLED", True),
                patch.object(settings, "RELAY_KEY", "fixture-relay-value"),
                patch.object(forwarder, "get_async_httpx_client", return_value=mocked),
            ):
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=local),
                    base_url="http://fixture.local",
                    trust_env=False,
                ) as client:
                    missing = await client.post("/v1/responses/input_tokens", json=payload)
                    self.assertEqual(missing.status_code, 401)
                    self.assertEqual(len(calls), 0)

                    direct = await client.post("/v1/responses/input_tokens", json=payload, headers=headers)
                    self.assertEqual(direct.status_code, 200)
                    self.assertEqual(direct.json(), {"input_tokens": 3})

                    proxy = await client.post("/v1/proxy", json={
                        "method": "POST", "path": "/v1/responses/input_tokens", "body": payload,
                    }, headers=headers)
                    self.assertEqual(proxy.status_code, 200)
                    self.assertEqual(proxy.json(), direct.json())

                    reject_stream = await client.post("/v1/proxy", json={
                        "method": "POST", "path": "/v1/responses/input_tokens", "body": {**payload, "stream": True},
                    }, headers=headers)
                    self.assertEqual(reject_stream.status_code, 403)
                    self.assertEqual(len(calls), 2)

                    reject_method = await client.post("/v1/proxy", json={
                        "method": "PATCH", "path": "/v1/responses/input_tokens", "body": payload,
                    }, headers=headers)
                    self.assertEqual(reject_method.status_code, 403)
                    self.assertEqual(len(calls), 2)

                    rejected = await client.post("/v1/responses/input_tokens", json={
                        **payload, "input": "synthetic invalid",
                    }, headers=headers)
                    self.assertEqual(rejected.status_code, 400)
                    self.assertEqual(rejected.json(), {"error": {"message": "synthetic error"}})

                    retrieve = await client.get("/v1/responses/fixture-response", headers=headers)
                    self.assertEqual(retrieve.status_code, 200)
                    self.assertEqual(retrieve.json(), {"id": "fixture-response"})

        self.assertEqual(len(calls), 4)
