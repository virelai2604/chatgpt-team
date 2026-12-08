"""OAuth 2.1 for `/mcp`, so ChatGPT can connect without a static key.

Why this exists
---------------
ChatGPT's "add custom MCP server" flow offers OAuth, no auth, or OAuth-or-none.
It has no field for a static API key or bearer token, and public plugin
submissions explicitly do not support fixed bearer tokens. `/mcp` was guarded
only by `RELAY_KEY`, so ChatGPT could not connect to it.

This module makes the relay its own **single-owner** OAuth authorization server
on top of the MCP SDK's handlers (metadata, `/authorize`, `/token`, `/register`,
`/revoke`, PKCE and RFC 8707 resource indicators all come from the SDK):

* **Owner login.** `/authorize` sends the browser to `/oauth/login`, where the
  owner types `RELAY_KEY` once. Nobody else can complete a login.
* **Stateless.** Client registrations, authorization codes, access tokens and
  refresh tokens are HMAC-signed, self-contained strings. They survive Render
  restarts and need no database. Only single-use code tracking and revocation
  are in memory (best effort). To revoke everything, rotate `MCP_OAUTH_SECRET`,
  or `RELAY_KEY` if no separate secret is set.
* **Redirect allowlist.** Dynamic registration only accepts redirect URIs on
  `MCP_OAUTH_REDIRECT_HOSTS` (default: ChatGPT's hosts plus localhost). That
  stops someone registering their own callback and phishing the owner's login.
* **`RELAY_KEY` keeps working.** `RelayAuthMiddleware` accepts either the relay
  key or a valid access token on `/mcp`, so scripts and the SDK are unchanged.

Environment
-----------
* `MCP_PUBLIC_BASE_URL` — issuer / public origin. Default `https://ai.lafiel.me`.
* `MCP_OAUTH_SECRET` — signing key. If unset, one is derived from `RELAY_KEY`.
  OAuth is disabled when neither is set.
* `MCP_OAUTH_REDIRECT_HOSTS` — comma-separated hosts allowed in redirect URIs.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import os
import secrets
import time
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urlparse

from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    RefreshToken,
    RegistrationError,
    TokenError,
    construct_redirect_uri,
)
from mcp.server.auth.routes import (
    build_resource_metadata_url,
    create_auth_routes,
    create_protected_resource_routes,
)
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions, RevocationOptions
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from pydantic import AnyHttpUrl
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Route

from app.core.config import settings

SCOPE = "mcp"
ACCESS_TTL = 3600  # 1 hour
REFRESH_TTL = 30 * 24 * 3600  # 30 days
CODE_TTL = 300  # 5 minutes
LOGIN_TTL = 600  # 10 minutes to finish the login form
LOGIN_PATH = "/oauth/login"
DEFAULT_REDIRECT_HOSTS = "chatgpt.com,chat.openai.com,localhost,127.0.0.1"

# Brute-force brake on the owner login: a global window, because client IPs
# behind Render's proxy can be spoofed through X-Forwarded-For.
LOGIN_MAX_FAILURES = 10
LOGIN_WINDOW_SECONDS = 900


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class Signer:
    """`<kind>.<payload>.<sig>`: a typed, HMAC-SHA256-signed JSON payload."""

    def __init__(self, key: bytes) -> None:
        self._key = key

    def _sig(self, kind: str, payload: str) -> str:
        return _b64(hmac.new(self._key, f"{kind}.{payload}".encode(), hashlib.sha256).digest())

    def sign(self, kind: str, data: Dict[str, Any]) -> str:
        payload = _b64(json.dumps(data, separators=(",", ":"), sort_keys=True).encode())
        return f"{kind}.{payload}.{self._sig(kind, payload)}"

    def verify(self, kind: str, token: str) -> Optional[Dict[str, Any]]:
        try:
            k, payload, sig = token.split(".")
        except (ValueError, AttributeError):
            return None
        if k != kind or not hmac.compare_digest(sig, self._sig(kind, payload)):
            return None
        try:
            data = json.loads(_unb64(payload))
        except (ValueError, json.JSONDecodeError):
            return None
        exp = data.get("exp")
        if exp is not None and time.time() > float(exp):
            return None
        return data

    def derive(self, label: str) -> str:
        return _b64(hmac.new(self._key, label.encode(), hashlib.sha256).digest())


class OwnerOAuthProvider:
    """Single-owner OAuth authorization server provider for the MCP SDK."""

    def __init__(self, *, signing_key: bytes, base_url: str, redirect_hosts: Set[str]) -> None:
        self.signer = Signer(signing_key)
        self.base_url = base_url.rstrip("/")
        self.resource = f"{self.base_url}/mcp"
        self.redirect_hosts = redirect_hosts
        self._used_codes: Dict[str, float] = {}
        self._revoked: Dict[str, float] = {}
        self._login_failures: List[float] = []

    # ---- clients (RFC 7591 dynamic registration, stateless) -----------------

    def _client_secret(self, client_id: str) -> str:
        return self.signer.derive(f"client-secret:{client_id}")

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        for uri in client_info.redirect_uris or []:
            host = (urlparse(str(uri)).hostname or "").lower()
            if host not in self.redirect_hosts:
                raise RegistrationError(
                    error="invalid_redirect_uri",
                    error_description=(
                        f"redirect host {host!r} is not allowed; add it to MCP_OAUTH_REDIRECT_HOSTS on the relay"
                    ),
                )
        # The SDK returns this same object as the registration response, so the
        # random id it minted is swapped for a signed, self-contained one.
        record = client_info.model_dump(mode="json", exclude={"client_id", "client_secret"})
        record["iat"] = int(time.time())
        client_id = self.signer.sign("cid", record)
        client_info.client_id = client_id
        if client_info.client_secret is not None:
            client_info.client_secret = self._client_secret(client_id)

    async def get_client(self, client_id: str) -> Optional[OAuthClientInformationFull]:
        record = self.signer.verify("cid", client_id)
        if record is None:
            return None
        record.pop("iat", None)
        record["client_id"] = client_id
        if record.get("token_endpoint_auth_method") not in (None, "none"):
            record["client_secret"] = self._client_secret(client_id)
        return OAuthClientInformationFull.model_validate(record)

    # ---- authorization: hand off to the owner login page --------------------

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        request = self.signer.sign(
            "login",
            {
                "cid": client.client_id,
                "name": client.client_name,
                "redirect_uri": str(params.redirect_uri),
                "explicit": params.redirect_uri_provided_explicitly,
                "state": params.state,
                "scopes": params.scopes or [SCOPE],
                "challenge": params.code_challenge,
                "resource": params.resource or self.resource,
                "exp": int(time.time()) + LOGIN_TTL,
            },
        )
        return construct_redirect_uri(f"{self.base_url}{LOGIN_PATH}", request=request)

    def _login_locked(self) -> bool:
        cutoff = time.time() - LOGIN_WINDOW_SECONDS
        self._login_failures = [t for t in self._login_failures if t > cutoff]
        return len(self._login_failures) >= LOGIN_MAX_FAILURES

    def check_owner(self, password: str) -> bool:
        """Constant-time RELAY_KEY check, rate limited."""
        if self._login_locked():
            return False
        expected = (settings.RELAY_KEY or "").encode()
        ok = bool(expected) and hmac.compare_digest(password.encode(), expected)
        if not ok:
            self._login_failures.append(time.time())
        return ok

    def issue_code(self, login: Dict[str, Any]) -> str:
        return self.signer.sign(
            "code",
            {
                "cid": login["cid"],
                "redirect_uri": login["redirect_uri"],
                "explicit": login["explicit"],
                "scopes": login["scopes"],
                "challenge": login["challenge"],
                "resource": login["resource"],
                "sub": "owner",
                "jti": secrets.token_urlsafe(16),
                "exp": int(time.time()) + CODE_TTL,
            },
        )

    # ---- codes and tokens ---------------------------------------------------

    def _prune(self) -> None:
        now = time.time()
        for store in (self._used_codes, self._revoked):
            for key in [k for k, exp in store.items() if exp < now]:
                del store[key]

    async def load_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: str
    ) -> Optional[AuthorizationCode]:
        data = self.signer.verify("code", authorization_code)
        if data is None or data["cid"] != client.client_id or data["jti"] in self._used_codes:
            return None
        return AuthorizationCode(
            code=authorization_code,
            scopes=data["scopes"],
            expires_at=float(data["exp"]),
            client_id=data["cid"],
            code_challenge=data["challenge"],
            redirect_uri=data["redirect_uri"],
            redirect_uri_provided_explicitly=data["explicit"],
            resource=data["resource"],
            subject=data["sub"],
        )

    def _issue_tokens(self, client_id: str, scopes: List[str], resource: Optional[str], subject: str) -> OAuthToken:
        now = int(time.time())
        common = {"cid": client_id, "scopes": scopes, "resource": resource or self.resource, "sub": subject}
        access = self.signer.sign("at", {**common, "jti": secrets.token_urlsafe(12), "exp": now + ACCESS_TTL})
        refresh = self.signer.sign("rt", {**common, "jti": secrets.token_urlsafe(12), "exp": now + REFRESH_TTL})
        return OAuthToken(access_token=access, expires_in=ACCESS_TTL, scope=" ".join(scopes), refresh_token=refresh)

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode
    ) -> OAuthToken:
        data = self.signer.verify("code", authorization_code.code)
        if data is None or data["jti"] in self._used_codes:
            raise TokenError(error="invalid_grant", error_description="authorization code is invalid or used")
        self._prune()
        self._used_codes[data["jti"]] = float(data["exp"])
        return self._issue_tokens(client.client_id, authorization_code.scopes, authorization_code.resource, "owner")

    async def load_refresh_token(self, client: OAuthClientInformationFull, refresh_token: str) -> Optional[RefreshToken]:
        data = self.signer.verify("rt", refresh_token)
        if data is None or data["cid"] != client.client_id or data["jti"] in self._revoked:
            return None
        return RefreshToken(
            token=refresh_token,
            client_id=data["cid"],
            scopes=data["scopes"],
            expires_at=int(data["exp"]),
            resource=data["resource"],
            subject=data["sub"],
        )

    async def exchange_refresh_token(
        self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: List[str]
    ) -> OAuthToken:
        data = self.signer.verify("rt", refresh_token.token)
        if data is None or data["jti"] in self._revoked:
            raise TokenError(error="invalid_grant", error_description="refresh token is invalid or revoked")
        # Rotate: the old refresh token stops working.
        self._prune()
        self._revoked[data["jti"]] = float(data["exp"])
        return self._issue_tokens(client.client_id, scopes or refresh_token.scopes, refresh_token.resource, "owner")

    async def load_access_token(self, token: str) -> Optional[AccessToken]:
        data = self.signer.verify("at", token)
        if data is None or data["jti"] in self._revoked or data.get("resource") != self.resource:
            return None
        return AccessToken(
            token=token,
            client_id=data["cid"],
            scopes=data["scopes"],
            expires_at=int(data["exp"]),
            resource=data["resource"],
            subject=data["sub"],
            claims={"iss": self.base_url},
        )

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        for kind in ("at", "rt"):
            data = self.signer.verify(kind, token.token)
            if data is not None:
                self._prune()
                self._revoked[data["jti"]] = float(data["exp"])


# ---- owner login page ------------------------------------------------------

_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Authorize relay access</title>
<style>
:root{{color-scheme:light dark}}body{{font:16px/1.5 system-ui,sans-serif;max-width:28rem;margin:3rem auto;padding:0 1rem}}
input,button{{font:inherit;width:100%;padding:.6rem;margin:.4rem 0;box-sizing:border-box}}
.err{{color:#c0392b}}code{{word-break:break-all}}
</style></head><body>
<h1>Authorize relay access</h1>
<p><strong>{client}</strong> is asking to use the ChatGPT Team relay's MCP tools on your behalf.</p>
<p>After you approve, it is sent back to <code>{redirect_host}</code>.</p>
{error}
<form method="post" action="{action}">
<input type="hidden" name="request" value="{request}">
<label for="key">Relay key</label>
<input id="key" name="relay_key" type="password" autocomplete="current-password" required autofocus>
<button type="submit">Approve</button>
</form>
<p>Not expecting this? Close the page. Nothing is shared until you approve.</p>
</body></html>"""


def _login_page(login: Dict[str, Any], request_token: str, error: str = "", status: int = 200) -> HTMLResponse:
    body = _PAGE.format(
        client=html.escape(login.get("name") or "An MCP client"),
        redirect_host=html.escape(urlparse(login["redirect_uri"]).hostname or "?"),
        error=f'<p class="err">{html.escape(error)}</p>' if error else "",
        action=LOGIN_PATH,
        request=html.escape(request_token, quote=True),
    )
    return HTMLResponse(
        body,
        status_code=status,
        headers={"Cache-Control": "no-store", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer"},
    )


def _login_routes(provider: OwnerOAuthProvider) -> List[Route]:
    async def login(request: Request) -> Response:
        if request.method == "GET":
            token = request.query_params.get("request", "")
        else:
            form = await request.form()
            token = str(form.get("request", ""))
        data = provider.signer.verify("login", token)
        if data is None:
            return HTMLResponse("Login request is invalid or expired. Start again from ChatGPT.", status_code=400)
        if request.method == "GET":
            return _login_page(data, token)

        if provider._login_locked():
            return _login_page(data, token, "Too many failed attempts. Try again in 15 minutes.", status=429)
        if not provider.check_owner(str(form.get("relay_key", ""))):
            return _login_page(data, token, "That key is not correct.", status=401)
        code = provider.issue_code(data)
        return RedirectResponse(construct_redirect_uri(data["redirect_uri"], code=code, state=data["state"]), 302)

    return [Route(LOGIN_PATH, endpoint=login, methods=["GET", "POST"])]


# ---- wiring ----------------------------------------------------------------


def build_provider() -> Optional[OwnerOAuthProvider]:
    """Return the provider, or None when no signing key can be formed."""
    secret = os.getenv("MCP_OAUTH_SECRET") or ""
    if secret:
        key = secret.encode()
    elif settings.RELAY_KEY:
        key = hmac.new(settings.RELAY_KEY.encode(), b"mcp-oauth-signing-v1", hashlib.sha256).digest()
    else:
        return None
    base = os.getenv("MCP_PUBLIC_BASE_URL") or "https://ai.lafiel.me"
    hosts = os.getenv("MCP_OAUTH_REDIRECT_HOSTS") or DEFAULT_REDIRECT_HOSTS
    return OwnerOAuthProvider(
        signing_key=key,
        base_url=base,
        redirect_hosts={h.strip().lower() for h in hosts.split(",") if h.strip()},
    )


def oauth_routes(provider: OwnerOAuthProvider) -> List[Route]:
    # AuthSettings keeps a path-less issuer path-less ("https://host", no trailing
    # slash). RFC 8414 compares issuers as exact strings; a bare AnyHttpUrl adds "/".
    urls = AuthSettings(issuer_url=provider.base_url, resource_server_url=provider.resource, validate_token_resource=False)
    issuer = urls.issuer_url
    routes = create_auth_routes(
        provider=provider,
        issuer_url=issuer,
        client_registration_options=ClientRegistrationOptions(enabled=True, default_scopes=[SCOPE]),
        revocation_options=RevocationOptions(enabled=True),
    )
    resource_routes = create_protected_resource_routes(
        resource_url=urls.resource_server_url,
        authorization_servers=[issuer],
        scopes_supported=[SCOPE],
        resource_name="ChatGPT Team relay MCP",
    )
    # Some clients probe the root metadata path instead of the path-suffixed one.
    root_alias = [
        Route("/.well-known/oauth-protected-resource", endpoint=r.endpoint, methods=r.methods)
        for r in resource_routes
    ]
    return routes + resource_routes + root_alias + _login_routes(provider)


def www_authenticate(provider: Optional[OwnerOAuthProvider]) -> str:
    """The challenge that tells an MCP client where to start OAuth (RFC 9728 §5.1)."""
    if provider is None:
        return 'Bearer realm="mcp"'
    meta = build_resource_metadata_url(AnyHttpUrl(provider.resource))
    return f'Bearer realm="mcp", resource_metadata="{meta}"'
