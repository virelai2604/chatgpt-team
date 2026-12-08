# tests/test_upstream_pins.py
"""The upstream pin manifests must stay well-formed and unambiguous.

Why this exists
---------------
`AGENTS.md` ranks `reference/` as a reference tier, so a pin that is malformed or
silently duplicated is read as fact. Two failure modes have already happened here:

- A pin was once read from the *fork's* HEAD rather than `upstream/main`, so it
  recorded a fork merge commit that does not exist upstream. Full 40-character
  SHAs from the canonical clone_url are the guard against that.
- The 2026-08 pins went unrefreshed for nearly four months while 12 of 14
  repositories moved, and nothing in the repo indicated which file was current.

These tests check only the mechanical properties -- shape, uniqueness, and that
exactly one manifest claims to be current. They deliberately do NOT hit the
network: whether a SHA is still upstream's HEAD is a refresh decision, not a
test failure, and a test that fails because OpenAI shipped a commit would be
noise.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

MANIFESTS = sorted((Path(__file__).resolve().parent.parent / "reference" / "manifests").glob("openai_upstream_pins_*.json"))
SHA40 = re.compile(r"^[0-9a-f]{40}$")


def _load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def test_there_are_manifests_to_check() -> None:
    assert MANIFESTS, "no openai_upstream_pins_*.json found — were they moved?"


@pytest.mark.parametrize("path", MANIFESTS, ids=lambda p: p.name)
def test_every_pin_is_a_full_sha_from_the_canonical_remote(path: Path) -> None:
    doc = _load(path)
    repos = doc.get("repos")
    assert repos, f"{path.name}: no `repos` array"

    for r in repos:
        name = r.get("name", "<unnamed>")
        assert SHA40.match(r.get("pinned_commit", "")), (
            f"{path.name}: {name} pinned_commit is not a full 40-char SHA — "
            "an abbreviated or non-SHA value cannot be resolved later"
        )
        # Pins must come from openai's own remote, never a fork: reading HEAD from
        # a fork clone once recorded a merge commit that does not exist upstream.
        assert r.get("clone_url") == f"https://github.com/{name}.git", (
            f"{path.name}: {name} clone_url is {r.get('clone_url')!r}, not the canonical "
            "github.com/<name>.git — pins read from a fork are not upstream pins"
        )
        if "previous_pinned_commit" in r:
            assert r["previous_pinned_commit"] != r["pinned_commit"], (
                f"{path.name}: {name} records a previous_pinned_commit identical to the "
                "current one, which says the pin moved when it did not"
            )


@pytest.mark.parametrize("path", MANIFESTS, ids=lambda p: p.name)
def test_no_repo_is_pinned_twice_in_one_manifest(path: Path) -> None:
    names = [r["name"] for r in _load(path)["repos"]]
    dupes = sorted({n for n in names if names.count(n) > 1})
    assert not dupes, f"{path.name}: pinned more than once, so which SHA wins is undefined: {dupes}"


def test_exactly_one_manifest_is_current() -> None:
    """A superseded manifest must say so, or stale SHAs read as live ones."""
    current = [p for p in MANIFESTS if "superseded_by" not in _load(p)]
    assert len(current) == 1, (
        "exactly one pin manifest may be current; "
        f"these claim to be: {[p.name for p in current]}. "
        "Add `superseded_by` to the older ones."
    )
    for p in MANIFESTS:
        doc = _load(p)
        if "superseded_by" in doc:
            target = Path(__file__).resolve().parent.parent / doc["superseded_by"]
            assert target.is_file(), f"{p.name}: superseded_by points at {doc['superseded_by']}, which does not exist"
