# tests/test_audit_retirement_detection.py
"""`deprecated: true` cannot tell a dead endpoint from a living one.

Why this exists
---------------
On 2026-12-08 this repo marked `/v1/images/variations` and the `/v1/videos` family
`deprecated=True` and kept serving them, on the stated principle that deprecation
withdraws advertising rather than capability. The principle is right; the premise
was wrong. Both had already been switched off -- variations on 2026-05-12 (HTTP
410), the Videos API on 2026-09-24 -- so the relay went on offering callers a dead
API for months.

The audit script could not have caught it: OpenAI sets `deprecated: true` for both
the still-working and the switched-off, and states the shutdown in prose instead.
Two carriers, both in openai-openapi@84a02f9:

  - `x-openai-enum-deprecations`, keyed by path -- and those keys carry the `/v1`
    prefix, unlike the keys of `paths:`
  - the operation's own description

These tests pin the detection against small fixtures rather than the real spec, so
they make no network call and do not go red when OpenAI ships a change.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "audit_upstream_paths.py"
_spec = importlib.util.spec_from_file_location("audit_upstream_paths", _SCRIPT)
assert _spec and _spec.loader
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)


# Shaped after the real document: the enum entry is buried in a component schema,
# keyed with the /v1 prefix, while the paths: keys have none.
SPEC = {
    "paths": {
        "/videos": {"get": {"deprecated": True, "description": "List recently generated videos."}},
        "/videos/{video_id}": {"get": {"deprecated": True, "description": "Fetch metadata."}},
        "/images/variations": {
            "post": {
                "deprecated": True,
                "description": "Image variations retired on May 12, 2026. Requests return HTTP 410. Use image edits.",
            }
        },
        "/images/generations": {"post": {"description": "Create an image."}},
        "/embeddings": {"post": {"description": "Create an embedding."}},
    },
    "components": {
        "schemas": {
            "CreateBatchRequest": {
                "properties": {
                    "endpoint": {
                        "enum": ["/v1/responses", "/v1/videos"],
                        "x-openai-enum-deprecations": {
                            "/v1/videos": {"message": "The Videos API shut down on September 24, 2026."},
                        },
                    }
                }
            }
        }
    },
}


def test_enum_deprecations_are_found_however_deep_they_are_nested() -> None:
    """The real entry sits inside components.schemas.*.properties.*, not near paths."""
    found = audit._enum_deprecations(SPEC)
    assert "/v1/videos" in found, (
        "the x-openai-enum-deprecations walk missed a nested entry — this is the only "
        "place the Videos API shutdown is stated"
    )
    assert "September 24, 2026" in found["/v1/videos"]


def test_a_shutdown_stated_in_the_description_is_detected() -> None:
    notice = audit._retirement_notice(SPEC, "/images/variations", audit._enum_deprecations(SPEC))
    assert notice and "retired on May 12, 2026" in notice


def test_a_shutdown_stated_in_an_enum_entry_is_detected_despite_the_v1_prefix() -> None:
    """paths: keys have no /v1; enum keys do. Comparing them raw finds nothing."""
    notice = audit._retirement_notice(SPEC, "/videos", audit._enum_deprecations(SPEC))
    assert notice and "shut down on September 24, 2026" in notice


def test_child_paths_inherit_the_group_shutdown_and_say_so() -> None:
    """A shutdown is stated once on the group root; children carry no notice."""
    notice = audit._retirement_notice(SPEC, "/videos/{video_id}", audit._enum_deprecations(SPEC))
    assert notice, "/videos/{video_id} is part of a shut-down API but was not flagged"
    assert "[inherited from /v1/videos]" in notice, (
        "an inherited notice must be labelled, not quoted as if it named this path"
    )


@pytest.mark.parametrize("path", ["/images/generations", "/embeddings"])
def test_live_endpoints_are_not_flagged(path: str) -> None:
    """Without this the detector could 'pass' by flagging everything."""
    assert audit._retirement_notice(SPEC, path, audit._enum_deprecations(SPEC)) is None


def test_deprecated_alone_does_not_mean_retired() -> None:
    """The distinction the whole module exists for."""
    spec = {"paths": {"/batches": {"get": {"deprecated": True, "description": "List your batches."}}}}
    assert audit._retirement_notice(spec, "/batches", audit._enum_deprecations(spec)) is None, (
        "a merely-deprecated endpoint must not be reported as retired, or the audit "
        "would tell maintainers to delete routes that still work"
    )
