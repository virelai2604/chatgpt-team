# chatgpt-team-relay

A stable, minimal-risk OpenAI relay focused on **ChatGPT Actions compatibility** with a **BIFL (buy-it-for-life)** maintenance posture.

## Why this exists

This relay is designed to:

- Support **ChatGPT Actions** with an **Actions-safe OpenAPI subset**
- Provide a **strictly guarded proxy** (`/v1/proxy`) for allowlisted JSON endpoints
- Implement **Actions-friendly wrappers** for endpoints Actions cannot call directly (multipart, binary, colon paths)
- Enforce long-term safety via a **coverage guardrail**: every endpoint must be classified as one of:
  - Actions wrapper
  - Proxy-allowlisted
  - Explicitly excluded

## API surfaces (intentional separation)

### 1) Canonical APIs (`/v1/*`)
These are the primary relay endpoints mirroring OpenAI-style paths (where safe).

Examples:
- `/v1/responses`
- `/v1/embeddings`
- `/v1/images/*`
- `/v1/videos/*` (canonical forwarding; some paths require wrappers for Actions)

### 2) Actions-safe wrappers (`/v1/actions/*`)
Actions cannot reliably call multipart or binary endpoints; wrappers convert JSON (often base64) into upstream-compatible requests.

Examples:
- `/v1/actions/files/upload` (JSON → multipart for `/v1/files`)
- `/v1/actions/uploads/*` (resumable upload wrappers)
- `/v1/actions/images/edits`, `/v1/actions/images/variations` (JSON wrapper surfaces)
- `/v1/actions/videos` + `/v1/actions/videos/generations` + `/v1/actions/videos/{video_id}/remix`
- `/v1/actions/responses/stream` (SSE wrapper)

### 3) Guarded proxy (`/v1/proxy`)
Generic relay endpoint that forwards allowlisted upstream paths only.

- Regex-based allowlist + normalization
- Explicit blocks for:
  - `:` paths (e.g. `/v1/responses:stream`)
  - `/content` binary downloads
  - multipart endpoints (e.g. `/v1/files`, `/v1/videos`)

### 4) OpenAPI outputs
- Full schema: `GET /openapi.json`
- Actions subset: `GET /openapi.actions.json`

The Actions schema is **curated** (subset) to expose only Actions-safe endpoints.

## Key guardrails (BIFL rules)

- Do not expose binary `/content` endpoints to Actions.
- Do not expose multipart endpoints directly to Actions.
- Do not expose wildcard `{path}` routers in Actions OpenAPI.
- The proxy allowlist must remain conservative.
- Every new endpoint must be assigned to exactly one policy bucket:
  - Actions wrapper
  - Proxy allowlisted
  - Explicitly excluded  
  Otherwise the coverage report must fail.

## Quickstart

### Requirements
- Python 3.12+ (`pyproject.toml` requires `>=3.12`; production runs 3.13)
- `uvicorn`, `fastapi`, and project dependencies installed

### Run locally

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Realtime GA (direct OpenAI, not the relay)

The relay intentionally does not expose a Realtime WebSocket proxy or the
retired beta session route. For a trusted server, connect directly to
`wss://api.openai.com/v1/realtime?model=gpt-realtime` using the server's
OpenAI bearer credential; do not send a beta header. For a browser/mobile
client, mint a short-lived client secret server-side at
`POST /v1/realtime/client_secrets` and use the GA WebRTC calls endpoint.
Do not expose a long-lived API key to a browser.

For GA session updates, set `session.type` to `realtime`, specify
`output_modalities`, and nest audio configuration under `session.audio`.
Consume GA output events (`response.output_text.delta`,
`response.output_audio.delta`, `response.output_audio_transcript.delta`).
See [OpenAI Realtime GA guide](https://developers.openai.com/api/docs/guides/realtime).

The relay does not need `OPENAI_REALTIME_BETA` or `RELAY_REALTIME_WS_ENABLED`.
`REALTIME_MODEL` may remain in a separate direct Realtime client's environment.
The relay also no longer needs `OPENAI_ASSISTANTS_BETA`; uploads remain supported.
Remove obsolete variables from a running service only after checking its
release and other consumers, because saving hosting environment changes can
restart or redeploy that service. The text default remains independently
configured through `DEFAULT_MODEL`.

## OpenAI Workspace Source Policy

This repository stores distilled source-of-truth documents, runbooks, policies,
manifests, and small verification checkpoints for the OpenAI Workspace Project.

Do not commit raw chat archives, large ZIP bundles, local database files,
generated eval spam, backup files, cache files, or secrets. When raw artifacts
are needed, add a small manifest or checksum-backed checkpoint instead.

See `docs/policies/` for the write-target, database-role, index-exclusion, and
index-pointer policies, and `docs/status/` for dated verification checkpoints.
