#!/usr/bin/env python3
"""Compare the relay's served routes against OpenAI's official OpenAPI document.

Why this exists
---------------
The relay's route set is maintained by hand against an API that only grows. Between
the 2026-08-15 and 2026-12-08 pins, OpenAI added 76 paths and 7 whole endpoint
groups, and newly deprecated 8 paths -- two of which the relay serves. None of that
is visible from inside this repo, and a docs refresh does not surface it either.

This script makes that comparison a command instead of an investigation.

It reports three things:

  1. served-but-absent   -- a path the relay serves that OpenAI does not. Either a
                            deliberate alias (which MUST rewrite via upstream_path,
                            see app/routes/images.py) or a route that can only 404.
  2. deprecation drift   -- a path OpenAI marks deprecated that the relay does not,
                            or the reverse.
  3. coverage            -- endpoint groups OpenAI serves that the relay does not,
                            as a capability-gap view.

The /v1 trap
------------
OpenAI's document omits the /v1 prefix because its server URL is
https://api.openai.com/v1. Comparing raw strings reports every path as drift and
means nothing; this script strips the prefix and asserts a control path to prove
the comparison is live.

Usage
-----
    # spec from the pinned commit in reference/manifests/openai_upstream_pins_*.json
    git clone --depth 1 --filter=blob:none --sparse \
        https://github.com/openai/openai-python.git /tmp/op
    git -C /tmp/op sparse-checkout set api_reference

    python scripts/audit_upstream_paths.py /tmp/op/api_reference/openapi.transformed.yml

Exits non-zero if deprecation drift is found; served-but-absent paths and coverage
gaps are reported but do not fail, since both are often deliberate.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

# Relay-local surfaces that have no upstream counterpart by design.
LOCAL_PREFIXES = (
    "/v1/actions", "/actions", "/v1/bifl", "/v1/health", "/health",
    "/v1/proxy", "/v1/manifest", "/openapi", "/mcp", "/.well-known",
)
METHODS = ("get", "post", "put", "patch", "delete")


def _strip_v1(path: str) -> str:
    return path[3:] if path.startswith("/v1/") else path


def _group(path: str) -> str:
    """Top-level segment, e.g. /v1/videos/{id}/content -> /videos."""
    return "/" + path.strip("/").split("/")[0]


def _deprecated_methods(doc: dict, path: str) -> set[str]:
    """The methods on `path` that are marked deprecated.

    Per-method, not per-path. Collapsing a path's methods with any() hides drift:
    with GET and POST both deprecated upstream, un-marking only GET still leaves
    the path "deprecated" because POST is, and the audit reports nothing. Codex
    caught this on #80; reproduced by un-marking GET /v1/videos alone, which the
    old version passed and the per-operation test in tests/ correctly failed.
    """
    ops = doc["paths"].get(path) or {}
    return {m for m in METHODS if (ops.get(m) or {}).get("deprecated")}


def main(spec_path: str) -> int:
    spec = yaml.safe_load(Path(spec_path).read_text(encoding="utf-8"))

    from app.main import app  # imported late: loading the app is slow and noisy

    served_doc = app.openapi()
    official = set(spec["paths"])
    served = set(served_doc["paths"])

    # Control: prove the prefix handling is right before trusting any comparison.
    if "/models" not in official or "/v1/models" in official:
        print("CONTROL FAILED: the spec's path shape is not what this script assumes.")
        print("  Expected '/models' present and '/v1/models' absent.")
        return 2

    proxied = sorted(
        p for p in served
        if not p.startswith(LOCAL_PREFIXES) and ":" not in p and "{path" not in p
    )

    print(f"official paths: {len(official)}   relay served: {len(served)}   proxied: {len(proxied)}\n")

    absent = [p for p in proxied if _strip_v1(p) not in official]
    print(f"== served but absent from the official spec ({len(absent)})")
    for p in absent:
        print(f"   {p}  ->  {_strip_v1(p)}")
    print("   Each must be a deliberate alias that rewrites via upstream_path, or it 404s.\n")

    drift = []
    for p in proxied:
        up = _strip_v1(p)
        if up not in official:
            continue
        upstream_dep = _deprecated_methods(spec, up)
        relay_dep = _deprecated_methods(served_doc, p)
        # Only methods the relay actually serves can drift.
        served_methods = {m for m in METHODS if m in (served_doc["paths"].get(p) or {})}
        for method in sorted(served_methods):
            if (method in upstream_dep) != (method in relay_dep):
                drift.append((f"{method.upper()} {p}", method in upstream_dep, method in relay_dep))

    print(f"== deprecation drift ({len(drift)})")
    for name, up_dep, relay_dep in drift:
        print(f"   {name}: upstream deprecated={up_dep}, relay deprecated={relay_dep}")
    if not drift:
        print("   none — the relay's markers match upstream.")
    print()

    official_groups: dict[str, int] = {}
    for p in official:
        official_groups[_group(p)] = official_groups.get(_group(p), 0) + 1
    served_groups = {_group(_strip_v1(p)) for p in served if p.startswith("/v1/")}

    gaps = sorted(g for g in official_groups if g not in served_groups)
    print(f"== official endpoint groups the relay does not serve ({len(gaps)})")
    for g in gaps:
        print(f"   {g:34} {official_groups[g]:3} paths")

    return 1 if drift else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
