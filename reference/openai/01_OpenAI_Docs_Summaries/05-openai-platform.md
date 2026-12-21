---
source_id: oa_docs_platform_overview
title: OpenAI Platform
category: openai_docs
source_urls:
  - https://platform.openai.com/docs
  - https://developers.openai.com/api/docs
  - https://github.com/openai/openai-openapi
  - https://github.com/openai/openai-python
  - https://github.com/openai/openai-node
  - https://developers.openai.com/api/docs/deprecations
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — top-level paths, servers, securitySchemes, ModelIdsShared/ModelIdsResponses enums, x-openai-enum-deprecations — and diffed against the July baseline (a327690). SDK versions read from openai-python main (_version.py, _client.py), PyPI and the npm registry. GPT-6 positioning/launch dates web-searched (developers.openai.com and openai.com are 403/blocked to automated fetch). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -E '^  /' | sort -u
---

# OpenAI Platform

> Provenance: Endpoint families, model IDs and shutdown dates below are derived from the openai-openapi spec (`openapi.yaml`, master @21ddab3, `info.version: 2.3.0`, `servers[0].url: https://api.openai.com/v1`) fetched 2026-12-08 and diffed against the 2026-07-14 baseline. SDK versions from the SDK repos/registries the same day. GPT-6 launch framing is web-searched only (secondary sources) — platform/developers.openai.com return 403 to automated fetch.

> **Update 2026-12-21 (openai-openapi @84a02f9, diffed against @21ddab3):**
> - **Paths 261 → 272, none removed.** New: org-level webhook endpoints (`/organization/webhook_endpoints` with rotate_secret and test, `/organization/webhook_event_types`), text watermarking (org and project), API-key expiry policy (org and project), and Agents API outcome evaluations (`/agents/sessions/{id}/outcomes/{id}/evaluations`).
> - **Newly marked deprecated:** all **self-serve fine-tuning** operations (`/fine_tuning/jobs*`, checkpoint permissions, `/fine_tuning/alpha/graders/*`), which shut down **2026-12-15**; existing fine-tuned models serve until their base model shuts down. Also `POST /completions` (base models shut down 2026-09-28) and every `/threads*` operation (Assistants, shut down 2026-08-26).
> - **Shutdown messages now explicit:** the Videos API and all `sora-2*` models shut down **2026-09-24**. `gpt-image-1.5` and `gpt-image-1-mini` shut down 2026-12-01; `gpt-image-2` shuts down **2027-02-10**. `gpt-live-1` and `gpt-realtime-2` shut down 2027-06-01. `gpt-image-1`'s replacement is now named as `gpt-image-2.6-sunburst` or `-flare`.
> - **New model IDs:** `gpt-6.3-astra` (+ `-healthcare`, `-law`), `gpt-6-luna-healthcare`, `gpt-6.1-terra-healthcare`, `gpt-live-1.2`. Removed from the spec: `gpt-5.3-codex`, `gpt-realtime-2025-08-25`.
> - **SDKs:** Python `openai` **3.74.1** (2026-12-18); Node `openai` **7.80.0**.
> - **Relay:** `scripts/audit_upstream_paths.py` reports **0 deprecation drift**. The relay serves none of the newly deprecated groups except `/v1/videos*`, which is already marked deprecated and withdrawn from Actions and MCP.

## What it is
The OpenAI Platform (platform.openai.com / developers.openai.com) is the developer surface for OpenAI's models: a REST API served from a single base URL (`https://api.openai.com/v1`), plus official SDKs, dashboard, keys/projects, usage/billing, and reference docs. All model calls are HTTPS requests authenticated with a bearer API key. The **Responses API** remains the recommended primitive for new projects (unified, agentic, built-in tools); **Chat Completions** is still served. The spec's default example model is now **`gpt-6.2-astra`** (was a GPT-5.x id in July).

## Endpoint families (from openai-openapi @21ddab3, verified 2026-12-08)
The spec grew from **162 → 261** top-level paths since July; none were removed. Grouped by family (leading `/v1` base omitted; the spec lists paths without the version prefix but serves them under `https://api.openai.com/v1`). **New since July** marked ★.

- **Responses** — `/responses`, `/responses/{id}`, `.../cancel`, `.../input_items`, `/responses/input_tokens`, `/responses/compact`. ★ Each also has a `?beta=true` twin (operationId `beta_*`) that takes an optional `OpenAI-Beta` header; the only beta value in the spec is `responses_multi_agent=v1`.
- **Chat Completions** — `/chat/completions`, `/chat/completions/{id}`, `.../messages`. Legacy text **Completions** at `/completions`.
- **Conversations** (stateful) — `/conversations`, `/conversations/{id}`, `.../items`, `.../items/{item_id}`.
- **Embeddings** — `/embeddings`.
- **Images** — `/images/generations`, `/images/edits`, `/images/variations`.
- **Audio** — `/audio/speech`, `/audio/transcriptions`, `/audio/translations`, `/audio/voices` (★ `DELETE /audio/voices/{voice_id}`), `/audio/voice_consents`.
- **Realtime** — `/realtime/sessions`, `/realtime/client_secrets`, `/realtime/transcription_sessions`, `/realtime/translations/client_secrets`, `/realtime/calls` (+ accept/hangup/refer/reject).
- ★ **Live** — `/live/sessions` (+ accept/reject/refer/hangup/fork/content). Separate voice API on `gpt-live-1` / `gpt-live-1.1` (WebRTC or outbound SIP). See `14-realtime.md`.
- ★ **Agents** (37 paths) — `/agents`, `/agents/sessions` (+ turns/items/events/artifacts/subagents/traces), `/agents/environments` (+ templates/files), `/agents/automations` (+ invocations/pause/resume), `/agents/memory_stores` (+ notes), `/agents/history_stores`. Managed agent runtime.
- ★ **Vaults** — `/vaults`, `/vaults/{id}/credentials` (write-only secrets for agent tools; project key auth).
- ★ **Decisions** — `POST /decisions` (classification/scoring questions over an input).
- ★ **Content provenance** — `POST /content_provenance_checks` (detect OpenAI provenance signals in an image/audio file).
- ★ **Safety** — `GET /safety/alerts/{id}`, `GET /safety/cases/{id}`.
- ★ **Webhooks** — `/webhook_endpoints` (+ rotate_secret, test), `/webhook_event_types` (project-scoped, standard key).
- **Video** — `/videos`, `/videos/edits`, `/videos/extensions`, `/videos/remix`, `/videos/characters`, `/videos/{id}/content`.
- **Batch** — `/batches`, `/batches/{id}`, `/batches/{id}/cancel`.
- **Files** — `/files`, `/files/{id}`, `/files/{id}/content`; large uploads via `/uploads` (+ parts/complete/cancel).
- **Vector Stores** — `/vector_stores`, `/vector_stores/{id}`, `.../files`, `.../file_batches`, `.../search`.
- **Fine-tuning** — `/fine_tuning/jobs` (+ cancel/pause/resume/events/checkpoints), `/fine_tuning/checkpoints/.../permissions`, `/fine_tuning/alpha/graders/{run,validate}`.
- **Evals** — `/evals`, `/evals/{id}`, `/evals/{id}/runs`, `.../output_items`, ★ `.../runs/{run_id}/cancel`.
- **Moderations** — `/moderations`. **Models** — `/models`, `/models/{model}`.
- **Assistants (beta)** — `/assistants`, `/threads`, `.../messages`, `.../runs`. Tagged `deprecated: true` in the spec's navigation; superseded by Responses/Conversations.
- **Containers** (Code Interpreter) — `/containers`, `.../files`, `.../files/{id}/content`.
- **Skills** — `/skills`, `/skills/{id}` (+ versions/content). **ChatKit** — `/chatkit/sessions`, `/chatkit/threads`, `.../items`.
- **Administration** (admin key) — `/organization/*` now 80 paths (was 46): projects, users, groups, roles, invites, api_keys, admin_api_keys, service_accounts, rate_limits, certificates, usage/*, costs, audit_logs, plus ★ spend limits/alerts, service-tier settings, model/hosted-tool permissions, data retention, external keys/storage, workload identity, health alert rules. Detail in `15-api-keys-projects-organizations.md`.

Note: `/organization/*` endpoints authenticate with an **Admin API key** (`AdminApiKeyAuth`), distinct from the standard project key (`ApiKeyAuth`). `/vaults`, `/webhook_endpoints` and `/safety/*` use the standard key.

## Models in the spec (ModelIdsShared, verified 2026-12-08)
- **GPT-6 family** (new since July): `gpt-6-astra`, `gpt-6.2-astra`, `gpt-6-sol`, `gpt-6.1-sol`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`. Responses-only domain variants also listed: `gpt-6-cyber`, `gpt-6-rosalind`, `gpt-6.2-astra-law`, `*-healthcare`.
- Still listed: `gpt-5.6-sol/terra/luna`, `gpt-5.5` (+ `gpt-5.5-pro`, Responses-only), `gpt-5.4` (+mini/nano), `gpt-5.2` (+pro), `gpt-5.1`.
- Positioning (web search, secondary sources only — verify on the pricing page): Astra is described as the flagship reasoning tier (launched ~2026-09-03); Sol/Luna launched ~2026-09-22 with lower prices. Exact pricing conflicts between sources — not recorded here.
- **Shutdowns** (from `x-openai-enum-deprecations` in the spec): `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3`, `o3-pro` → **2026-12-11**; `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` (and their snapshots, except `gpt-4o-2024-05-13` which went 2026-10-23) → **2027-01-14**; `gpt-5.1`, `gpt-5.4-nano` → **2027-04-01**. Already past: `gpt-5-codex`, `gpt-5.1-codex(-max)`, `o3/o4-mini-deep-research`, `computer-use-preview`, `*-search-preview` (2026-07-23); `o1`, `o1-pro`, `o3-mini`, `o4-mini`, `gpt-4.1-nano`, `gpt-4-turbo`, `gpt-3.5-turbo` (2026-10-23).

## SDKs & auth (base_url, Authorization: Bearer, projects/keys)
- **Base URL**: `https://api.openai.com/v1` (single `servers` entry in the spec).
- **Auth**: HTTP bearer. `securitySchemes`: `ApiKeyAuth` (normal endpoints) and `AdminApiKeyAuth` (org/admin). Keys are scoped to a **project** within an **organization**; optional `OpenAI-Organization` / `OpenAI-Project` headers select context.
- **Python SDK** (`openai` on PyPI) — latest **3.66.0** (2026-12-07). The 3.x line uses its own `httpx2` transport; the client now also reads `OPENAI_ADMIN_KEY` (`admin_api_key`), `OPENAI_WEBHOOK_SECRET`, and accepts `workload_identity` (keyless auth) and `data_residency`.
- **Node/TypeScript SDK** (`openai` on npm) — latest **7.71.0** (2026-12-05).
- Both SDKs default to the base URL above and read `OPENAI_API_KEY`; `base_url`/`baseURL` is overridable, which is what makes OpenAI-compatible relays work. (Python: `data_residency` cannot be combined with `base_url`.)

## Relevance to this repo (the relay is an OpenAI-compatible passthrough to /v1)
Clients point their SDK's `base_url`/`baseURL` at the relay instead of `https://api.openai.com/v1`, keep the `Authorization: Bearer` header, and call the same paths. The relay registers explicit routers for responses, chat, embeddings, images, videos, models, files, uploads, vector_stores, conversations, containers and batches (`app/routes/register_routes.py`), plus a guarded `/v1/proxy` whose blocklist rejects `/v1/admin`, `/v1/webhooks`, `/v1/moderations`, `/v1/uploads`, `/v1/audio` and `*/content` / `*/results` paths (`app/routes/proxy.py`). Realtime was deliberately removed (see AGENTS.md). None of the new families (Live, Agents, Vaults, Decisions, admin additions, webhook endpoints) has a dedicated relay route.

## Verify / TODO
- Re-run the verify command to refresh the path list; spec @21ddab3 was `info.version` **2.3.0** with 261 paths on 2026-12-08.
- GPT-6 tiering (Astra vs Sol vs Terra vs Luna) and prices are from secondary web sources only — confirm on the live models/pricing pages.
- Relay default is `gpt-5.5` (`app/core/config.py`, `render.yaml`) — not on a shutdown list. `examples/agents/*` and `examples/mone/*` defaulted to `gpt-4o-mini` (shuts down **2027-01-14**); moved to `gpt-5.5` on 2026-12-08.
- SDK versions move fast; confirm `openai` (PyPI) and `openai` (npm) at publish time.
