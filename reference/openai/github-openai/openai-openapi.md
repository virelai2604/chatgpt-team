---
source_id: gh_openai_openapi
title: openai/openai-openapi — OpenAPI 3.1 spec for the OpenAI REST API
category: github_reference
source_urls:
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/main/openapi.yaml
retrieved_at: 2026-12-21
pinned_commit: 84a02f9accbb47ea4a377d271406f0e571c64bcb
fetch_method: blobless clone (--depth 50, deepened to 21ddab3); README read; openapi.json parsed with python3 -I (info, servers, paths, deprecated flags) at HEAD and at 21ddab3 for the diff
pull_status: fetched
verify: the spec is regenerated from upstream several times a week. Re-pull before asserting a path or field exists
---

# openai/openai-openapi

> Provenance: `fetched` 2026-12-21 at `84a02f9` (last commit 2026-12-21, "Clarify image URL
> format in API specification"). **60 commits** since `21ddab3` (2026-12-08), the commit
> AGENTS.md audits against. Reference only, not vendored.

Machine-readable description of the OpenAI REST API. The repo is just `openapi.yaml`
(~4.7 MB) and `openapi.json` (~5.6 MB), both generated artifacts synced automatically
from OpenAI's internal source. PRs to the spec are not accepted. **Active** (near-daily commits).

## Facts at HEAD

- `openapi: 3.1.0`, `info.version` **2.3.0** (unchanged since 21ddab3). Git tags stop at
  `2.0.0`, so use the commit hash, not tags, to pin.
- **272 paths / 437 operations** (21ddab3: 261 paths). 0 removed, 11 added: org API-key expiry
  policy, org/project text watermarking, org webhook endpoints and event types, and agent-session
  outcome evaluations. None is on the relay's surface.
- **The `/v1` prefix trap:** `servers: [{url: https://api.openai.com/v1}]`, and path keys omit
  `/v1` (`/responses`, not `/v1/responses`). Strip `/v1` from relay routes before comparing.
  Some keys also embed a query string (`/responses?beta=true`, `/responses/compact?beta=true`),
  so path-diff scripts must normalise these.
- 42 paths are `deprecated: true`. Newly deprecated since 21ddab3: `/completions` (the spec says
  all base models shut down 2026-09-28), all `/fine_tuning/*` (the spec says self-serve
  fine-tuning shut down 2026-12-15), and all `/threads*` (Assistants shut down 2026-08-26).
  Still deprecated: `/evals*` (shut down 2026-11-30), `/videos*`, `/images/variations`
  (the spec says "retired on May 12, 2026. Requests return HTTP 410"), and `/audio/translations`
  (shutdown 2027-02-26).
- Present and relevant: `/responses/compact`, `/realtime/client_secrets`,
  `/realtime/translations/client_secrets`, `/conversations`, `/containers`, `/skills`.

## How this repo uses it

- `scripts/audit_upstream_paths.py` and `app/api/action_schemas.py` read **openai-python's**
  `api_reference/openapi.transformed.yml`, not this repo. The transformed spec is what the
  Python SDK is generated from.
- The reference-docs refresh diffs this repo directly (summaries cite `@21ddab3` / `@84a02f9`).
- AGENTS.md says the endpoint surface was "audited against `openai/openai-openapi` @21ddab3".
  None of the 60 newer commits removes a path the relay forwards, so that audit still holds.

## Relevance to this relay

**Reference, but load-bearing**: it is the ground truth for "does this path exist upstream" and
for deprecation flags. The relay does not forward `/completions`, `/fine_tuning`, `/threads` or
`/assistants`, so the new deprecations need no route change.
