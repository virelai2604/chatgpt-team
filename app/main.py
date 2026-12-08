from __future__ import annotations

import contextlib
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.sse import actions_router as sse_actions_router
from app.api.sse import router as sse_router
from app.api.tools_api import router as tools_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.mcp_oauth import build_provider, oauth_routes
from app.mcp_server import mount_mcp
from app.middleware.p4_orchestrator import P4OrchestratorMiddleware
from app.middleware.relay_auth import RelayAuthMiddleware
from app.routes.register_routes import register_routes
from app.utils.error_handler import register_exception_handlers
from app.utils.logger import relay_log as logger


def _get_bool_setting(value: object, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"1", "true", "yes", "on"}:
            return True
        if v in {"0", "false", "no", "off"}:
            return False
    return default


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings)

    holder: dict = {}

    @contextlib.asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        # The MCP session manager needs a running task group for /mcp requests.
        async with holder["mcp"].run():
            yield

    app = FastAPI(
        title="chatgpt-team-relay",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOW_ORIGINS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
        allow_credentials=_get_bool_setting(settings.CORS_ALLOW_CREDENTIALS, default=True),
    )

    # Relay error payloads. Registered before the routers so every route below
    # returns the `relay_error` shape from app/utils/error_handler.py instead of
    # FastAPI's defaults ({"detail": ...} and a bare "Internal Server Error").
    register_exception_handlers(app)

    # Always install relay auth middleware.
    # Whether it enforces auth is controlled at request-time (settings flags),
    # which is required for tests that monkeypatch settings without rebuilding the app.
    app.add_middleware(RelayAuthMiddleware)

    # Correlation IDs. Starlette builds the middleware stack in reverse, so adding
    # this AFTER RelayAuthMiddleware makes it the outer layer — which is what stamps
    # x-request-id on auth rejections too, the responses you most want to trace.
    # Honours an inbound x-request-id and echoes it back on every response.
    app.add_middleware(P4OrchestratorMiddleware)

    if getattr(settings, "RELAY_AUTH_ENABLED", False) and getattr(settings, "RELAY_KEY", ""):
        logger.info("Relay auth enabled (RELAY_AUTH_ENABLED=true).")
    else:
        logger.info("Relay auth disabled (RELAY_AUTH_ENABLED=false or RELAY_KEY missing).")

    # Register all route modules
    register_routes(app)

    # Tool manifest / helper endpoints
    app.include_router(tools_router)

    # SSE streaming endpoints (non-Actions + Actions wrapper)
    app.include_router(sse_router)
    app.include_router(sse_actions_router)

    # MCP server at /mcp: the replacement for the Custom GPT Actions path, which
    # retires on 2026-12-11. Guarded by RelayAuthMiddleware like every /v1 route.
    holder["mcp"] = mount_mcp(app)

    # OAuth 2.1 for /mcp (ChatGPT's custom-MCP setup offers OAuth or none, never a
    # static key). Registered before the /.well-known static mount so the OAuth
    # metadata routes win. RelayAuthMiddleware reads app.state.mcp_oauth.
    app.state.mcp_oauth = build_provider()
    if app.state.mcp_oauth is not None:
        app.router.routes.extend(oauth_routes(app.state.mcp_oauth))

    # Static assets. RelayAuthMiddleware has always exempted /static/ (relay_auth.py:46)
    # but nothing ever mounted it, so every path under it 404'd — including the plugin
    # manifest. /.well-known is mounted at the root because that is where clients look
    # for ai-plugin.json.
    static_dir = Path(__file__).resolve().parent.parent / "static"
    if static_dir.is_dir():
        app.mount("/static", StaticFiles(directory=static_dir), name="static")
        well_known = static_dir / ".well-known"
        if well_known.is_dir():
            app.mount("/.well-known", StaticFiles(directory=well_known), name="well-known")

    return app


app = create_app()
