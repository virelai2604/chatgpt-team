from __future__ import annotations

import hmac
from typing import Optional

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings


# Paths that should remain reachable without relay auth:
# - health checks
# - OpenAPI + manifest (ChatGPT Actions)
# - docs (optional)
_PUBLIC_PATHS = {
    "/",
    "/health",
    "/v1/health",
    "/manifest",
    "/openapi.json",
    "/openapi.actions.json",
    "/docs",
    "/redoc",
    # OAuth for /mcp (app/mcp_oauth.py). These authenticate the caller themselves:
    # /token checks the client, /oauth/login checks RELAY_KEY.
    "/authorize",
    "/token",
    "/register",
    "/revoke",
    "/oauth/login",
}

_MCP_PATH = "/mcp"


def _unauthorized(request: Request, detail: str) -> JSONResponse:
    """401, plus the OAuth challenge on /mcp so an MCP client knows where to log in."""
    headers = {}
    if request.url.path == _MCP_PATH:
        from app.mcp_oauth import www_authenticate

        headers["WWW-Authenticate"] = www_authenticate(getattr(request.app.state, "mcp_oauth", None))
    return JSONResponse(status_code=401, content={"detail": detail}, headers=headers)


def _extract_relay_key(request: Request) -> Optional[str]:
    # Preferred header
    x_key = request.headers.get("X-Relay-Key")
    if x_key:
        return x_key.strip()

    # Bearer fallback
    auth = (request.headers.get("Authorization") or "").strip()
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()

    return None


class RelayAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Public endpoints (no auth).
        if (
            request.url.path in _PUBLIC_PATHS
            or request.url.path.startswith("/static/")
            # Plugin/Actions discovery must be readable before a client has a key.
            or request.url.path.startswith("/.well-known/")
        ):
            return await call_next(request)

        # If auth is disabled, do nothing.
        if not settings.RELAY_AUTH_ENABLED:
            return await call_next(request)

        # If Authorization exists but is not Bearer, return a message that includes "Bearer"
        # (tests assert this).
        auth = (request.headers.get("Authorization") or "").strip()
        if auth and not auth.lower().startswith("bearer "):
            return _unauthorized(request, "Authorization must be Bearer <relay_key> (or use X-Relay-Key).")

        # Auth is on but no key is configured. Fail loudly as a server fault rather
        # than 401ing every caller, which looks like a client problem.
        expected = settings.RELAY_KEY or ""
        if not expected:
            return JSONResponse(
                status_code=500,
                content={"detail": "Relay auth misconfigured: RELAY_AUTH_ENABLED is true but RELAY_KEY is empty"},
            )

        provided = _extract_relay_key(request)
        if not provided:
            return _unauthorized(request, "Missing relay key")

        # Constant-time compare: a plain `!=` short-circuits on the first differing
        # byte, which leaks the key one character at a time to a timing attack.
        if not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
            # /mcp also accepts an OAuth access token minted by app/mcp_oauth.py:
            # ChatGPT's MCP setup cannot send a static key.
            oauth = getattr(request.app.state, "mcp_oauth", None)
            if request.url.path == _MCP_PATH and oauth is not None and await oauth.load_access_token(provided):
                return await call_next(request)
            return _unauthorized(request, "Invalid relay key")

        return await call_next(request)
