"""Read-only BIFL metadata fetch contract; every upstream response is synthetic."""
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from fastapi import FastAPI

from app.routes import bifl


class BiflFetchGuardTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        app = FastAPI()
        app.include_router(bifl.router)
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                        base_url="http://fixture.local", trust_env=False)
        self.addAsyncCleanup(self.client.aclose)

    async def request(self, reply, file_id="file-A"):
        upstream = AsyncMock()
        upstream.__aenter__.return_value.get.return_value = reply
        with patch.object(bifl.httpx, "AsyncClient", return_value=upstream):
            answer = await self.client.post("/v1/bifl/fetch", json={"file_id": file_id})
        return answer, upstream.__aenter__.return_value.get

    async def test_success(self):
        record = {"id": "file-A", "object": "file", "filename": "fixture.txt", "bytes": 42}
        answer, get = await self.request(httpx.Response(200, json=record))
        self.assertEqual(answer.status_code, 200)
        self.assertEqual(answer.json(), {"object": "bifl.fetch", "file_id": "file-A", "record": record})
        self.assertTrue(get.call_args.args[0].endswith("/v1/files/file-A"))

    async def test_http_error_does_not_echo_upstream(self):
        for status in (301, 400, 401, 403, 404, 429, 500, 503):
            with self.subTest(status=status):
                answer, _ = await self.request(httpx.Response(status, json={"error": "fixture-private"}))
                self.assertEqual(answer.status_code, 502)
                self.assertNotIn("fixture-private", answer.text)
                self.assertNotIn("record", answer.json())

    async def test_malformed_json(self):
        answer, _ = await self.request(httpx.Response(200, text="<html>fixture-private</html>"))
        self.assertEqual(answer.status_code, 502)
        self.assertNotIn("fixture-private", answer.text)

    async def test_invalid_record(self):
        for value in ([], None, {}, {"id": "file-A", "object": "error"},
                      {"id": "file-B", "object": "file", "filename": "fixture.txt"},
                      {"id": "file-A", "object": "file", "filename": 2}):
            with self.subTest(value=value):
                answer, _ = await self.request(httpx.Response(200, json=value))
                self.assertEqual(answer.status_code, 502)

    async def test_unsafe_ids_no_upstream(self):
        for file_id in ("", "../models", "file-A?x=y", "file-A#tag", "file-A/contents", "file-A%2f", "file-A\\"):
            with self.subTest(file_id=file_id):
                answer, get = await self.request(httpx.Response(200, json={}), file_id=file_id)
                self.assertEqual(answer.status_code, 422)
                get.assert_not_awaited()

    async def test_transport_error(self):
        upstream = AsyncMock()
        upstream.__aenter__.return_value.get.side_effect = httpx.ConnectError("fixture-private")
        with patch.object(bifl.httpx, "AsyncClient", return_value=upstream):
            answer = await self.client.post("/v1/bifl/fetch", json={"file_id": "file-A"})
        self.assertEqual(answer.status_code, 502)
        self.assertNotIn("fixture-private", answer.text)

    async def test_r182_duplicate_metadata_identity(self):
        for body in (
            '{"id":"file-B","id":"file-A","object":"file","filename":"fixture.txt"}',
            '{"id":"file-A","object":"other","object":"file","filename":"fixture.txt"}',
            '{"id":"file-A","object":"file","filename":"fixture-private","filename":"fixture.txt"}',
        ):
            with self.subTest(body=body):
                answer, _ = await self.request(httpx.Response(200, content=body))
                self.assertEqual(answer.status_code, 502)
                self.assertNotIn("fixture-private", answer.text)
