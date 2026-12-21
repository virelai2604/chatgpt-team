---
category: api-surface
priority: P1
fetched: 2026-12-21
fetch_method: machine diff of api_reference/openapi.transformed.yml between two pinned commits of openai/openai-python, read from shallow clones; cross-checked against openai/openai-openapi openapi.yaml (21ddab3 → 84a02f9)
pull_status: fetched
source_url: https://github.com/openai/openai-python/blob/main/api_reference/openapi.transformed.yml
pins:
  - from: 606208213935df7e5c6cea1f23547fc78d42bb9f  # 2026-12-07
  - to:   f8be693bd1fc2c8e4f2e2e8d4270f7b26f93ccb8  # 2026-12-21
---

# OpenAI API surface: 2026-12-08 → 2026-12-21

Follow-up to `api-surface-delta-20260815-to-20261208.md`, using the same method.
Reproduce with `scripts/audit_upstream_paths.py`.

> **2026-12-22 verification boundary:** exact pinned spec path counts, first-segment groups and the 32 newly deprecated method/path operations were independently reconciled. The remaining narrative details (shutdown dates, model claims, and runtime implications) retain their historical review status and are not independently verified by this structural check. Consult the current official documentation and runtime tests before any configuration or route change.

## Scale

|                | 2026-12-08 (`60620821`) | 2026-12-21 (`f8be693b`) |
|---|---|---|
| paths          | 258 | 267 |
| path groups (first nonempty path segment) | 33 | 33 |
| document size  | 4.27 MB | 4.53 MB |

**+9 paths, 0 removed, no new endpoint groups.** `openai/openai-openapi` (`84a02f9`)
declares 272 paths. The five exact path keys missing from the transformed document are:
- `/organization`
- `/organization/api_key_expiry_policy`
- `/organization/api_key_settings`
- `/organization/projects/{project_id}/api_key_expiry_policy`
- `/organization/service_tier_settings`

## New paths (9, plus 2 in openai-openapi only)

| Area | Paths |
|---|---|
| Agents API: outcome evaluations | `/agents/sessions/{session_id}/outcomes/{outcome_id}/evaluations` (+ `/{evaluation_id}`) |
| Organization webhook endpoints | `/organization/webhook_endpoints` (+ `/{id}`, `/{id}/rotate_secret`, `/{id}/test`), `/organization/webhook_event_types` |
| Text watermarking | `/organization/text_watermarking`, `/organization/projects/{project_id}/text_watermarking` |
| API-key expiry policy (openai-openapi only) | `/organization/api_key_expiry_policy`, `/organization/projects/{project_id}/api_key_expiry_policy` |

None are served by the relay, and none need to be: they are admin and hosted-agent
surfaces outside its scope.

## Newly deprecated operations (32)

| Group | Ops | Reason in the spec |
|---|---|---|
| `/fine_tuning/*` (jobs, checkpoints, permissions, `alpha/graders/*`) | 14 | Self-serve fine-tuning shut down **2026-12-15**; existing fine-tuned models serve until their base model shuts down |
| `/threads/*` | 17 | The Assistants API shut down 2026-08-26 |
| `POST /completions` | 1 | All listed base models shut down 2026-09-28 |

**None touch a served route.** The relay serves no fine-tuning, Assistants or legacy
completions path, and `/fine_tuning` and `/threads` aren't in the `/v1/proxy`
allowlist. `audit_upstream_paths.py` reports **0 deprecation drift**.

Correction carried into `01_OpenAI_Docs_Summaries/10-evals.md`: the graders
endpoints were *not* deprecated on 2026-12-08 and now are.

## Shutdown messages that matter to the relay

From `x-openai-enum-deprecations` in `openai-openapi` @84a02f9:

| Model | Status | Relay impact |
|---|---|---|
| `sora-2`, `sora-2-pro` (+ snapshots) | Videos API and Sora shut down 2026-09-24 | `/v1/videos*` is still served but already marked deprecated and withdrawn from Actions and MCP. Removing it is now safe; that's a separate decision |
| `gpt-image-1` | Shut down 2026-10-23; replacement now named as `gpt-image-2.6-sunburst` / `-flare` | MCP `generate_image` already defaults to `gpt-image-2.6-sunburst` (#81) |
| `gpt-image-1.5`, `gpt-image-1-mini` | Shut down 2026-12-01 | Not used |
| `gpt-image-2` | Shutdown announced for 2027-02-10 | Not used |
| `gpt-live-1`, `gpt-realtime-2` | Shutdown announced for 2027-06-01 | No realtime or live routes |
| `gpt-4o-mini` / `gpt-5.1` | 2027-01-14 / 2027-04-01 (unchanged) | Comment in `examples/mone`; three test files use `gpt-5.1` |

New model IDs: `gpt-6.3-astra` (+ `-healthcare`, `-law`), `gpt-6-luna-healthcare`,
`gpt-6.1-terra-healthcare`, `gpt-live-1.2`. `gpt-6.3-astra` is now the model the
spec names in `Response` examples and `model` descriptions.

## Schema changes worth knowing

- **Responses `Tool` union:** added `clock` and `video_read`; removed `local_shell`.
- **`POST /responses/compact`** now also accepts `reasoning` and `tools`. The relay's
  compact route is a pass-through, so these work with no change.
- **`prompt` on Responses** now returns HTTP 400 `saved_prompts_deprecated`.
- **Image generation:** Sunburst and Flare accept custom `WIDTHxHEIGHT` sizes and
  `xhigh` / `max` quality.
- Vector stores, embeddings and prompt-caching schemas: no semantic change.

## Unchanged findings

The same three served-but-absent paths, all deliberate: `/v1/images` and
`/v1/videos/generations` (aliases that rewrite via `upstream_path`) and
`/v1/models/{model_id}` (parameter-name difference only).
