# tests/test_upstream_deprecations.py
"""Routes deprecated by OpenAI must say so in the relay's own schema.

Why this exists
---------------
The relay keeps serving endpoints OpenAI has deprecated but not yet switched off:
direct callers should not break on OpenAI's schedule. Such a route is marked
`deprecated=True` in the relay's own OpenAPI document and withdrawn from the
Actions subset, so models are not pointed at something going away.

Once an endpoint stops working upstream it is deleted instead, as realtime was.
Between the 2026-08-15 pin (10ee3f0d) and the 2026-12-08 pin (60620821), OpenAI
deprecated 8 paths; the two the relay served -- `/v1/images/variations` and the
`/v1/videos` family -- were marked here first, then deleted in 2026-12 once
openai/openai-openapi@84a02f9 confirmed both were shut down (variations retired
2026-05-12 with HTTP 410; the Videos API and Sora models on 2026-09-24).
`RETIRED_UPSTREAM` pins that they stay gone.

This test pins the expected set. It makes no network call: whether OpenAI has
since deprecated more is a refresh decision, not a test failure, and
`scripts/audit_upstream_paths.py` is what finds that. A test that went red because
OpenAI shipped a spec change would be noise.

Refreshing: run the audit script against the pinned spec. If it reports
deprecation drift, mark the route and update DEPRECATED_UPSTREAM below in the same
commit.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

pytestmark = pytest.mark.unit

# Operations OpenAI marks deprecated that the relay still serves. Empty since
# 2026-12-21: both entries (variations, videos) were shut down upstream and the
# routes deleted. Add an entry here, and deprecated=True on the route, when the
# audit script reports new deprecation drift.
DEPRECATED_UPSTREAM: set[str] = set()

# Operations shut down upstream and therefore deleted from the relay.
RETIRED_UPSTREAM = {
    "POST /v1/images/variations",
    "POST /v1/actions/images/variations",
    "GET /v1/videos",
    "POST /v1/videos",
    "POST /v1/videos/generations",
    "GET /v1/videos/{video_id}",
    "DELETE /v1/videos/{video_id}",
    "GET /v1/videos/{video_id}/content",
    "POST /v1/videos/{video_id}/remix",
    "POST /v1/actions/videos",
    "POST /v1/actions/videos/generations",
    "POST /v1/actions/videos/{video_id}/remix",
}

# Operations the relay itself marks deprecated that OpenAI never served: legacy
# aliases kept for old callers and rewritten to a real upstream path. Not upstream
# deprecations, so they are tracked apart from DEPRECATED_UPSTREAM.
RELAY_DEPRECATED_ALIASES = {
    "POST /v1/images",  # -> /v1/images/generations; see app/routes/images.py
}

METHODS = ("get", "post", "put", "patch", "delete")


def _served_ops() -> dict[str, dict]:
    doc = app.openapi()
    out: dict[str, dict] = {}
    for path, ops in doc["paths"].items():
        for method, op in ops.items():
            if method in METHODS:
                out[f"{method.upper()} {path}"] = op
    return out


def test_upstream_deprecated_routes_are_marked_deprecated() -> None:
    """An unmarked route tells clients it is current when OpenAI says otherwise."""
    ops = _served_ops()

    unknown = sorted(n for n in DEPRECATED_UPSTREAM if n not in ops)
    assert not unknown, (
        f"these are listed as deprecated upstream but are no longer served: {unknown}. "
        "If they were removed on purpose, drop them from DEPRECATED_UPSTREAM."
    )

    unmarked = sorted(n for n in DEPRECATED_UPSTREAM if not ops[n].get("deprecated"))
    assert not unmarked, (
        "OpenAI marks these deprecated but the relay's schema still advertises them "
        f"as current: {unmarked}. Add deprecated=True to the route decorator."
    )


def test_deprecated_routes_are_still_served() -> None:
    """Deprecation withdraws advertising, not capability.

    Direct callers must keep working until OpenAI actually removes the endpoint;
    this is what separates deprecation from retirement (realtime, videos,
    variations), which deletes the route outright.
    """
    served = set(app.openapi()["paths"])
    for name in sorted(DEPRECATED_UPSTREAM):
        path = name.split(" ", 1)[1]
        assert path in served, f"{path} stopped being served — deprecation is not removal"


def test_deprecated_routes_are_not_advertised_to_chatgpt() -> None:
    """Models must not be pointed at endpoints on their way out."""
    with TestClient(app, base_url="https://ai.lafiel.me") as client:
        advertised = set(client.get("/openapi.actions.json").json().get("paths", {}))

    leaked = sorted({name.split(" ", 1)[1] for name in DEPRECATED_UPSTREAM} & advertised)
    assert not leaked, (
        f"deprecated paths are in the Actions subset: {leaked}. "
        "Remove their group from actions_openapi_groups in _build_manifest()."
    )


def test_retired_routes_are_not_served(monkeypatch: pytest.MonkeyPatch) -> None:
    """A route that can only fail upstream is deleted, not kept as a trap."""
    # Auth off, or RelayAuthMiddleware answers 401 before routing and the status
    # check below passes without proving anything about the route table.
    monkeypatch.setattr(settings, "RELAY_AUTH_ENABLED", False, raising=False)

    ops = _served_ops()
    still = sorted(n for n in RETIRED_UPSTREAM if n in ops)
    assert not still, f"retired upstream but still served: {still}"

    with TestClient(app) as client:
        for name in sorted(RETIRED_UPSTREAM):
            method, path = name.split(" ", 1)
            url = path.replace("{video_id}", "video_123")
            status = client.request(method, url, json={}).status_code
            assert status in (404, 405), f"{name} answered {status}; it should not be routed"


def test_every_deprecated_op_is_accounted_for() -> None:
    """An empty DEPRECATED_UPSTREAM must mean 'none', not 'nobody updated this'.

    The marker tests above iterate DEPRECATED_UPSTREAM, so with that set empty
    they pass unconditionally. This one starts from the relay's own schema instead:
    every operation marked deprecated must be listed in exactly one set.
    """
    marked = {name for name, op in _served_ops().items() if op.get("deprecated")}
    # Non-vacuity: POST /v1/images is a known deprecated alias. If nothing is
    # marked at all, the schema walk is broken, not clean.
    assert marked, "no operation is marked deprecated; the schema walk found nothing"

    tracked = DEPRECATED_UPSTREAM | RELAY_DEPRECATED_ALIASES
    unaccounted = sorted(marked - tracked)
    assert not unaccounted, (
        f"marked deprecated in the relay's schema but tracked nowhere: {unaccounted}. "
        "Add each to DEPRECATED_UPSTREAM (OpenAI deprecated it) or "
        "RELAY_DEPRECATED_ALIASES (a relay-only alias)."
    )

    stale = sorted(RELAY_DEPRECATED_ALIASES - marked)
    assert not stale, f"listed as deprecated aliases but not marked deprecated: {stale}"
