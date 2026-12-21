# tests/test_upstream_deprecations.py
"""Routes deprecated by OpenAI must say so in the relay's own schema.

Why this exists
---------------
The relay keeps serving endpoints OpenAI has deprecated, deliberately: direct
callers should not break on OpenAI's schedule. The convention is to keep serving
them but withdraw them from the Actions subset, so models are not pointed at
something going away. Once an endpoint actually stops working upstream it is
deleted instead, as realtime and the Sora video routes were.

What was missing is the third part: saying so in the relay's own OpenAPI document.
Between the 2026-08-15 pin (10ee3f0d) and the 2026-12-08 pin (60620821), OpenAI
newly deprecated 8 paths. Two are served here -- `/v1/images/variations` and the
`/v1/videos` family -- and none of the seven affected operations carried
`deprecated=True`, so the relay advertised them as current for four months.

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

from app.main import app

pytestmark = pytest.mark.unit

# Operations OpenAI marks deprecated, as of the pinned spec commit
# 606208213935df7e5c6cea1f23547fc78d42bb9f (openai-python, 2026-12-07).
DEPRECATED_UPSTREAM = {
    "POST /v1/images/variations",
}

# The /v1/videos family used to be listed here. It was removed from the relay on
# 2026-12-21 once openai/openai-openapi@84a02f9 recorded that "The Videos API and
# Sora models shut down on September 24, 2026" -- deprecation became removal.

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
    this is what separates the variations treatment from realtime and Sora video,
    which were deleted outright once they could only fail upstream.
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
