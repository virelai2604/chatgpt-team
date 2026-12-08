# tests/test_mcp_oauth.py
"""OAuth 2.1 on /mcp: the flow ChatGPT's custom-MCP setup runs.

ChatGPT offers OAuth, no auth, or OAuth-or-none for a custom MCP server; it has
no field for a static key. These tests drive the whole flow the way ChatGPT
does (discovery -> dynamic registration -> authorize -> owner login -> PKCE code
exchange -> /mcp -> refresh -> revoke), and pin the attack cases: foreign
redirect hosts, wrong owner key, code replay, PKCE mismatch, tampered tokens,
refresh-token reuse and login brute force. They also check that RELAY_KEY still
works on /mcp for scripts.
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from typing import Any, Dict, Iterator, Optional
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import create_app

pytestmark = pytest.mark.unit

KEY = "oauth-unit-test-relay-key"
RESOURCE = "https://ai.lafiel.me/mcp"
REDIRECT = "https://chatgpt.com/connector_platform_oauth_redirect"
MCP_HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
    "MCP-Protocol-Version": "2025-11-25",
}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(settings, "RELAY_AUTH_ENABLED", True, raising=False)
    monkeypatch.setattr(settings, "RELAY_KEY", KEY, raising=False)
    monkeypatch.delenv("MCP_OAUTH_SECRET", raising=False)
    monkeypatch.delenv("MCP_PUBLIC_BASE_URL", raising=False)
    monkeypatch.delenv("MCP_OAUTH_REDIRECT_HOSTS", raising=False)
    with TestClient(create_app(), follow_redirects=False) as c:
        yield c


def _pkce() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


def _register(client: TestClient, redirect: str = REDIRECT, method: Optional[str] = None) -> Dict[str, Any]:
    body: Dict[str, Any] = {"redirect_uris": [redirect], "client_name": "ChatGPT"}
    if method:
        body["token_endpoint_auth_method"] = method
    return client.post("/register", json=body).json()


def _authorize(client: TestClient, reg: Dict[str, Any], challenge: str, state: str = "st-1") -> str:
    """Run /authorize and return the signed login-request token."""
    resp = client.get(
        "/authorize",
        params={
            "response_type": "code",
            "client_id": reg["client_id"],
            "redirect_uri": REDIRECT,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "state": state,
            "resource": RESOURCE,
        },
    )
    assert resp.status_code == 302, resp.text
    login = urlparse(resp.headers["location"])
    assert login.path == "/oauth/login"
    return parse_qs(login.query)["request"][0]


def _login(client: TestClient, request_token: str, key: str = KEY):
    return client.post("/oauth/login", data={"request": request_token, "relay_key": key})


def _token(client: TestClient, reg: Dict[str, Any], **form: str):
    data = {"client_id": reg["client_id"], **form}
    if reg.get("client_secret"):
        data["client_secret"] = reg["client_secret"]
    return client.post("/token", data=data)


def _full_flow(client: TestClient, method: Optional[str] = None) -> Dict[str, Any]:
    reg = _register(client, method=method)
    verifier, challenge = _pkce()
    login = _login(client, _authorize(client, reg, challenge))
    assert login.status_code == 302, login.text
    params = parse_qs(urlparse(login.headers["location"]).query)
    assert params["state"] == ["st-1"]
    tok = _token(
        client, reg, grant_type="authorization_code", code=params["code"][0], redirect_uri=REDIRECT, code_verifier=verifier
    )
    assert tok.status_code == 200, tok.text
    return {"reg": reg, "verifier": verifier, "code": params["code"][0], **tok.json()}


def _tools_list(client: TestClient, bearer: str):
    return client.post(
        "/mcp",
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
        headers={**MCP_HEADERS, "Authorization": f"Bearer {bearer}"},
    )


# ---- discovery -------------------------------------------------------------


def test_unauthenticated_mcp_returns_oauth_challenge(client: TestClient) -> None:
    resp = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, headers=MCP_HEADERS)
    assert resp.status_code == 401
    challenge = resp.headers["www-authenticate"]
    assert challenge.startswith("Bearer ")
    assert 'resource_metadata="https://ai.lafiel.me/.well-known/oauth-protected-resource/mcp"' in challenge


def test_discovery_metadata(client: TestClient) -> None:
    pr = client.get("/.well-known/oauth-protected-resource/mcp").json()
    assert pr["resource"] == RESOURCE
    assert pr["authorization_servers"] == ["https://ai.lafiel.me"]

    asm = client.get("/.well-known/oauth-authorization-server").json()
    assert asm["issuer"] == "https://ai.lafiel.me", "RFC 8414 issuer must match exactly (no trailing slash)"
    assert asm["code_challenge_methods_supported"] == ["S256"]
    assert asm["registration_endpoint"] == "https://ai.lafiel.me/register"

    # Existing static discovery still served alongside the OAuth routes.
    assert client.get("/.well-known/ai-plugin.json").status_code == 200


# ---- happy path ------------------------------------------------------------


@pytest.mark.parametrize("method", [None, "none"])
def test_full_flow_grants_mcp_access(client: TestClient, method: Optional[str]) -> None:
    """Confidential (client_secret_post) and public (PKCE-only) clients both work."""
    flow = _full_flow(client, method=method)
    assert flow["token_type"] == "Bearer"  # noqa: S105 - OAuth token type, not a secret
    assert flow["expires_in"] == 3600
    resp = _tools_list(client, flow["access_token"])
    assert resp.status_code == 200, resp.text
    assert {t["name"] for t in resp.json()["result"]["tools"]} >= {"search", "fetch"}


def test_relay_key_still_works_on_mcp(client: TestClient) -> None:
    assert _tools_list(client, KEY).status_code == 200


def test_registration_survives_a_restart(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Stateless: a client and token from one process work in a fresh app (a Render restart)."""
    flow = _full_flow(client)
    with TestClient(create_app(), follow_redirects=False) as fresh:
        assert _tools_list(fresh, flow["access_token"]).status_code == 200
        refreshed = _token(fresh, flow["reg"], grant_type="refresh_token", refresh_token=flow["refresh_token"])
        assert refreshed.status_code == 200, refreshed.text


# ---- refresh and revoke ----------------------------------------------------


def test_refresh_rotates_and_old_refresh_token_dies(client: TestClient) -> None:
    flow = _full_flow(client)
    first = _token(client, flow["reg"], grant_type="refresh_token", refresh_token=flow["refresh_token"])
    assert first.status_code == 200, first.text
    assert _tools_list(client, first.json()["access_token"]).status_code == 200

    replay = _token(client, flow["reg"], grant_type="refresh_token", refresh_token=flow["refresh_token"])
    assert replay.status_code == 400
    assert replay.json()["error"] == "invalid_grant"


def test_revoked_access_token_is_rejected(client: TestClient) -> None:
    flow = _full_flow(client)
    data = {"token": flow["access_token"], "client_id": flow["reg"]["client_id"]}
    if flow["reg"].get("client_secret"):
        data["client_secret"] = flow["reg"]["client_secret"]
    assert client.post("/revoke", data=data).status_code == 200
    assert _tools_list(client, flow["access_token"]).status_code == 401


# ---- attack cases ----------------------------------------------------------


def test_foreign_redirect_host_cannot_register(client: TestClient) -> None:
    resp = client.post("/register", json={"redirect_uris": ["https://evil.example/cb"], "client_name": "x"})
    assert resp.status_code == 400
    assert resp.json()["error"] == "invalid_redirect_uri"


def test_wrong_owner_key_is_refused(client: TestClient) -> None:
    reg = _register(client)
    _, challenge = _pkce()
    resp = _login(client, _authorize(client, reg, challenge), key="wrong")
    assert resp.status_code == 401
    assert "location" not in resp.headers


def test_login_locks_after_repeated_failures(client: TestClient) -> None:
    reg = _register(client)
    _, challenge = _pkce()
    request_token = _authorize(client, reg, challenge)
    for _ in range(10):
        _login(client, request_token, key="wrong")
    locked = _login(client, request_token, key=KEY)
    assert locked.status_code == 429, "the correct key must not get through while locked"


def test_code_cannot_be_replayed(client: TestClient) -> None:
    flow = _full_flow(client)
    again = _token(
        client,
        flow["reg"],
        grant_type="authorization_code",
        code=flow["code"],
        redirect_uri=REDIRECT,
        code_verifier=flow["verifier"],
    )
    assert again.status_code == 400


def test_pkce_mismatch_is_refused(client: TestClient) -> None:
    reg = _register(client)
    _, challenge = _pkce()
    login = _login(client, _authorize(client, reg, challenge))
    code = parse_qs(urlparse(login.headers["location"]).query)["code"][0]
    resp = _token(
        client, reg, grant_type="authorization_code", code=code, redirect_uri=REDIRECT, code_verifier="x" * 60
    )
    assert resp.status_code == 400


def test_tampered_or_foreign_tokens_are_rejected(client: TestClient) -> None:
    flow = _full_flow(client)
    kind, payload, sig = flow["access_token"].split(".")
    assert _tools_list(client, f"{kind}.{payload}.{sig[:-2]}AA").status_code == 401
    # A refresh token or a client id is not an access token, even though both are signed.
    assert _tools_list(client, flow["refresh_token"]).status_code == 401
    assert _tools_list(client, flow["reg"]["client_id"]).status_code == 401


def test_oauth_tokens_only_open_mcp_not_v1(client: TestClient) -> None:
    """An access token is scoped to /mcp; the /v1 API still needs the relay key."""
    flow = _full_flow(client)
    resp = client.get("/v1/models", headers={"Authorization": f"Bearer {flow['access_token']}"})
    assert resp.status_code == 401


def test_tokens_die_when_signing_secret_rotates(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    flow = _full_flow(client)
    monkeypatch.setenv("MCP_OAUTH_SECRET", "rotated-secret")
    with TestClient(create_app(), follow_redirects=False) as rotated:
        assert _tools_list(rotated, flow["access_token"]).status_code == 401
