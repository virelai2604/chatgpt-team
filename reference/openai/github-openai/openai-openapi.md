---
source_id: gh_openai_openapi
title: openai/openai-openapi — the published OpenAPI 3.1 document for the OpenAI API
category: github_reference
source_urls:
  - https://github.com/openai/openai-openapi
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), files read directly
pull_status: fetched
source_url: https://github.com/openai/openai-openapi
pinned_commit: 84a02f9accbb47ea4a377d271406f0e571c64bcb
priority: P1
verify: openapi.yaml is a generated artifact republished continuously; `info.version` does NOT move with it (it reads 2.3.0 in three copies with different path counts). Compare path counts, not version strings.
---

# openai/openai-openapi

> Provenance: `fetched` 2026-12-21 at `84a02f9` (upstream last commit 2026-12-21,
> "Clarify image URL format in API specification"). Reference only — not vendored.
> Resolves the open question carried in `_pending_summaries.md` since 2026-07-07.

## What it is

The machine-readable description of the OpenAI REST API, authored in **OpenAPI 3.1**
and published here as two generated artifacts. MIT-licensed. Actively maintained —
HEAD moved the day this snapshot was taken.

## Layout (the whole repo)

```
openapi.yaml            4.7 MB  — the spec, YAML
openapi.json            5.6 MB  — the same spec, JSON
README.md  CONTRIBUTING.md  SECURITY.md  AGENTS.md  LICENSE
assets/openai-api-reference.png
.github/workflows/generated-files.yml
```

There is no build, no code, and no test suite. `openapi.yaml` and `openapi.json` are
**generated publication artifacts** synchronised from an OpenAI-internal source; the
`Generated files unchanged` CI job rejects any pull request that touches either file,
including renames and deletions. Pull requests are limited to OpenAI employees; everyone
else files issues. Corrections are therefore made upstream and republished here — do not
expect a fix to arrive by PR.

The repo lists the SDKs generated from this document: `openai-python`, `openai-node`,
`openai-dotnet`, `openai-go`, `openai-java`, `openai-ruby`.

Tags exist but lag badly (`1.3.0`, `2.0.0` are the only two); the document's own
`info.version` reads `2.3.0`. **Pin by commit, not by tag or by `info.version`.**

## Is a separate pull worth it? — measured answer: yes, marginally

`_pending_summaries.md` recorded that `api_reference/openapi.transformed.yml` inside
`openai/openai-python` "already carries the same content" and asked whether pulling this
repo separately is still worth it. Measured on 2026-12-21, both at their own HEAD:

| Document | Commit | `info.version` | Paths | `/organization` paths | Webhooks | Schemas |
|---|---|---|---|---|---|---|
| `openai-openapi/openapi.yaml` | `84a02f9` (2026-12-21) | 2.3.0 | **272** | 89 | 34 | 2675 |
| `openai-python/api_reference/openapi.transformed.yml` | `f8be693` (2026-12-21) | 2.3.0 | **267** | 84 | 33 | 2665 |
| `openai-cli/api_reference/openapi.transformed.yml` | `2da68f9` (2026-12-20) | 2.3.0 | **249** | 81 | — | — |

They are **not the same document**:

- **5 paths exist only in `openai-openapi`**, all organization-admin surfaces:
  `/organization`, `/organization/api_key_expiry_policy`,
  `/organization/api_key_settings`, `/organization/service_tier_settings`,
  `/organization/projects/{project_id}/api_key_expiry_policy`.
  Zero paths exist only in the openai-python copy — it is a strict path subset.
- **1 webhook exists only here**: `agent_session_async_action_requested`.
- The schema sets diverge **both ways** — 55 names only in `openai-openapi`, 45 only in
  the openai-python copy. The python-only names are codegen artifacts
  (`ChatModel`, `FilePurpose`, `AssistantTool`, `CreateRunRequestWithoutStream`, …),
  which is what `.transformed.yml` means: it is a generator input, not a mirror.
- Supporting evidence that this is lag rather than deliberate exclusion: `openai-python`
  3.74.1 ships `resources/admin/organization/projects/service_tier_settings.py` — the
  *project*-level analogue — but has nothing for the *organization*-level paths above.
- `info.version` is `2.3.0` in all three copies despite 272 / 267 / 249 paths, so it is
  useless as a freshness signal.

### Does the difference matter to `scripts/audit_upstream_paths.py`?

For the relay's current route set, **no** — and that is worth stating so nobody treats
this as a reason to rewrite the script:

- The `/v1` trap the script guards against behaves identically in both. Neither document
  prefixes paths with `/v1` (0 of 272 and 0 of 267); both declare
  `servers: [{url: https://api.openai.com/v1}]`. The script's control assertion
  (`/models` present, `/v1/models` absent) passes against either.
- Deprecated operations are **identical**: 61 in each, with no operation deprecated in
  one and not the other. So the deprecation-drift check — the only part that exits
  non-zero — cannot change answer.
- The relay serves no `/v1/organization*` route (`app/routes/` has none), so
  served-but-absent cannot change either.

The one section that does change is **coverage**: the gap report would list `/organization`
at 89 paths rather than 84. That is a capability-gap view, not a gate.

**Conclusion.** Keep `openai-python`'s copy as the audit script's input — it is what the
script documents, what `app/api/action_schemas.py` was derived from, and it ships beside
the SDK the relay already pins. Pull this repo when the question is *what the API
currently offers*, especially anything organization/admin-shaped, because it is the
publication point and runs ahead of the SDK regeneration cycle by a handful of paths. The
cost is one more pin; the benefit is a document that is nobody's generator input.

Reproduce the comparison with the path/webhook/schema set diff above, or point
`scripts/audit_upstream_paths.py` at each file in turn.

## Getting the spec

```sh
curl -L https://raw.githubusercontent.com/openai/openai-openapi/main/openapi.yaml \
  -o openai-openapi.yaml
```
