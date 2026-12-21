# Repository Guidelines – ChatGPT Team Relay (Codex Max / MCP + Custom Action Focus)

This AGENTS.md applies to the entire `chatgpt-team` repo. The primary goal is to use FastAPI + OpenAI APIs to power private ChatGPT integrations for the owner/team, not to build a generic multi-user chat app. Since 2026-12 that means the MCP server at `/mcp`, packaged as a ChatGPT plugin. It replaces Custom GPT Actions: Custom GPTs retire 2026-12-11, and their Actions do not migrate.

---

## How you must read repo context

Read the working tree directly. It is the only source of truth.

This repo previously shipped two generated snapshots — `chatgpt_baseline.md` and
`chatgpt_changes.md` — that agents were told to treat as the codebase. Both were
pinned at merge-base `f267274` and had drifted badly, describing code that no longer
matched the tree. They have been removed, along with `chatgpt_sync.sh` and
`generate_tree.py` which produced them.

Rules:
- Read files from the tree; never rely on a snapshot of them.
- Never invent missing files. If a path you need does not exist, ask for it.

Scope that matters long-term:
- repo root: `pyproject.toml`, `render.yaml`, `OPENAI_REFERENCES.md`
- directories: `app/`, `tests/`, `static/`
- runnable examples (NOT part of the relay app): `examples/agents/`, `examples/bifl/`, `examples/mone/`
- OpenAI reference catalog: `reference/openai/` (`01_OpenAI_Docs_Summaries/`, `SOURCES.md`, `sources.json`, `openai-reference-manifest.jsonl`, snapshots)
Ignore everything else unless explicitly requested.

---

## Repo, Deployment & Environment

- GitHub (source of truth): https://github.com/virelai2604/chatgpt-team
- Primary deployment (Render, auto-deploy on push to `main`): https://chatgpt-team-relay.onrender.com
- Public URL (custom domain, use this to call the relay): https://ai.lafiel.me
- Hosted relay endpoint (OpenAI-compatible): `https://ai.lafiel.me/v1`
- Local workspace path varies (Windows: `...\Agent\Openclaw\chatgpt-team`; WSL/cloud: `/home/user/chatgpt-team`) — the GitHub repo is the source of truth.

Runtime:
- Python 3.12+ (production runs 3.13); dependencies pinned in `pyproject.toml`
  (fastapi, uvicorn, httpx 0.28, openai 3.x, pydantic 2.x). openai 3.x ships its own
  transport (httpx2) and no longer pulls httpx or certifi in, so the relay's explicit
  `httpx` pin is load-bearing. The SDK is used only for the `OpenAIError` type;
  forwarding is a transparent httpx pass-through.
- Relay implements an OpenAI-compatible REST API. Default FastAPI entrypoint: `app/main.py`.
- Primary routing/action logic lives in `app/routes/` and `app/api/`.
- Data files (SQLite, JSONL, temp artifacts) under `data/` are not part of the long-term "action relay" scope unless explicitly needed.

Current endpoint surface (as of 2026-12-08; audited against `openai/openai-openapi` @21ddab3):
- OpenAI SDK parity: `/v1/chat/completions`, `/v1/embeddings`, `/v1/responses` (including
  `/v1/responses/compact`, a pass-through to upstream compact), `/v1/models`, `/v1/images/*`,
  `/v1/files`, `/v1/uploads`, `/v1/batches`, `/v1/vector_stores`, `/v1/conversations`,
  `/v1/containers`. Every forwarded path exists in the spec. Relay-only
  wrappers live under `/v1/actions/*`.
- BIFL retriever (read-only): `/v1/bifl/health`, `/v1/bifl/search`, `/v1/bifl/fetch` (search needs `BIFL_VECTOR_STORE_ID`).
- MCP server at `/mcp` (`app/mcp_server.py`, Streamable HTTP, stateless, `mcp` 2.x):
  the primary ChatGPT path. Its tools call the relay's own routes in-process, so
  add forwarding logic to the routes, never to the tools. Auth: `RELAY_KEY` (scripts,
  SDK) **or** an OAuth 2.1 access token from the relay's own single-owner authorization
  server (`app/mcp_oauth.py`). ChatGPT's custom-MCP setup offers only OAuth or no auth,
  so OAuth is how ChatGPT connects. The owner approves once on `/oauth/login` with
  `RELAY_KEY`. OAuth tokens open `/mcp` only, never `/v1`.
- Actions-safe OpenAPI subset served at `/openapi.actions.json` (legacy Custom GPT
  import). Custom GPTs retire 2026-12-11 and their Actions do not migrate to plugins.
  Keep it accurate, but do not grow it.
- Health at `/v1/health`. Auth is relay-key based (`RELAY_KEY`); the real `OPENAI_API_KEY` stays server-side.

Removed, deliberately — do not re-add without checking why they went:
- **Realtime** (`/v1/realtime/*`, including the WebSocket proxy). `POST /v1/realtime/sessions`
  returned 404 from OpenAI, their SDK dropped the endpoint (`resources/realtime/` ships
  `client_secrets.py`, not `sessions.py`), and the supported pattern is the *browser*
  connecting to OpenAI directly over WebRTC using a token minted from
  `/v1/realtime/client_secrets` — not a server-side proxy hop. Removing it also freed the
  `websockets` dependency, which existed only for that route.
- **Sora video** (`/v1/videos/*`, `/v1/actions/videos/*`, the `videos_actions` manifest
  group and the `/v1/proxy` video allowlist entries). `openai/openai-openapi` @84a02f9
  (2026-12-21) stamps every `sora-2*` model with "The Videos API and Sora models shut
  down on September 24, 2026." The paths are still declared in the spec, but every call
  fails upstream, so `app/routes/videos.py` was deleted rather than kept as a deprecated
  pass-through. There is no replacement endpoint.
- **Image variations** (`/v1/images/variations`, `/v1/actions/images/variations`). Retired
  upstream on 2026-05-12, not "deprecated after July 2026" as this file used to say: the
  spec @84a02f9 says "Image variations retired on May 12, 2026. Requests return HTTP 410."
  Use `/v1/images/edits` with `gpt-image-2.6-flare` instead; generations and edits stay.

Assumptions:
- This repository is a private glue layer between ChatGPT and OpenAI APIs on behalf of the owner.
- Prefer small, auditable changes; avoid adding heavy “chat app” features unless explicitly requested.

---

## OpenAI reference stack (priority: Website → GitHub → Local)

When generating or checking anything related to OpenAI APIs, models, tools, SDKs, or platform behavior, follow this priority order:

1) OpenAI platform docs (primary):
- https://platform.openai.com/docs/
- API reference: https://platform.openai.com/docs/api-reference/
- Plugins (MCP-backed, the replacement for GPTs): https://developers.openai.com/plugins/build/plugins
- GPTs & Actions (legacy, retiring 2026-12-11): https://platform.openai.com/docs/gpts/actions

2) Official OpenAI GitHub repos (secondary):
- Python SDK: https://github.com/openai/openai-python
- OpenAPI spec: https://github.com/openai/openai-openapi

3) In-repo reference catalog (tertiary, provenance-stamped, preferred over the PDF):
- `reference/openai/01_OpenAI_Docs_Summaries/` — 17 topic summaries, last refreshed
  2026-12-08. Start here. Each file's frontmatter, and `manifest.jsonl`, records
  `pull_status`: `fetched` (from a fetchable GitHub source), `web_verified` (confirmed
  by web search only), or `summary_only`.
- `reference/openai/SOURCES.md` + `sources.json` — top-20 sources (docs + repos).
- `reference/openai/openai-reference-manifest.jsonl` — older accession ledger for the snapshots below (`pull_status`: `fetched` vs `summary_only`).
- Snapshots under `reference/openai/{workspace-agents,cookbook,apps-sdk,file-search,agents-sdk,tools-skills,github-openai}/`.
- Note: `summary_only` and `web_verified` entries are NOT authoritative. `developers.openai.com`
  and `help.openai.com` block automated fetch, so verify against the live URL before
  relying on exact fields.

Conflict rule:
1) Website
2) Official GitHub
3) In-repo reference catalog
4) Third-party repos

If you detect changes versus older examples, spell it out explicitly instead of silently following stale behavior.

### Cursor

Cursor reads this file natively, but it cannot scope it — `AGENTS.md` always applies in
full. `.cursor/rules/*.mdc` adds the scoping: `relay-routes` auto-attaches on
`app/routes/**` and `app/api/**`, `tests` on `tests/**`, and `openai-reference-priority`
is pulled in by description when a task touches an OpenAI endpoint or model.

They restate the constraints above that are expensive to rediscover — the forwarding
path-preservation trap, the `/v1`-prefix mismatch against OpenAI's spec, and the
vacuous-test traps. Keep them consistent with this file; `tests/test_cursor_rules.py`
only checks that each rule parses and that its globs match real files, not that its
content is still true.

---

## Codex / Agent Behavior (P4 “Analogy Hybrid Developer”)

For any coding, design, or explanation task in this repo, use this response pattern:

1) Answer first — short, direct, correct.
2) Analogy — 1–2 lines from another domain (systems, science, nature).
3) Steps / Pseudocode / Code — clear algorithm, then full code when relevant.
4) How to Run/Test — exact commands, curl examples, or test cases.

Maintain:
- Professional, concise language.
- Strong preference for reproducible commands and tests.
- No filler.

---

## Project Overview

This repo is a FastAPI relay and automation layer between ChatGPT (an MCP plugin, plus legacy GPT Actions) and OpenAI APIs.

Main components:
- `app/main.py` — FastAPI entrypoint.
- `app/routes/` — HTTP routes, including Custom Action endpoints.
- `app/api/` — forwarding logic to OpenAI (or the relay provider), tools integration.
- `app/core/config.py` — environment variables, timeouts, default models.
- `app/mcp_server.py` — the `/mcp` MCP server: tool definitions only; tools call the routes.
- `app/api/tools_api.py` — serves `/v1/manifest` and `/openapi.actions.json`,
  the curated Actions schema. Both are generated from the live routes; there is
  no checked-in OpenAPI file to maintain.
- `tests/` — pytest suite validating routes, tools, and basic flows.

---

## ChatGPT Integration Focus (MCP tools first, Actions legacy)

Goal: expose private ChatGPT capabilities powered by this relay. New capabilities go to
MCP tools on `/mcp`. Custom GPT Actions stop working 2026-12-11.

Principles:
- Each MCP tool or Action = a clear API surface:
  - Validate input.
  - Call upstream (OpenAI / other tools).
  - Return a clean, typed response.
- No hidden side effects:
  - Avoid writing to DB unless explicitly requested.
  - Avoid long-running background jobs unless supported and documented.

When implementing or changing an MCP tool:
1) Make the HTTP route work first (in `app/routes/`), with its own tests. The tool must
   call that route through the in-process client in `app/mcp_server.py`; never put
   upstream URLs or forwarding logic in a tool.
2) Register the tool in `build_mcp_server()` with a title and `ToolAnnotations`. Every tool
   currently declares `readOnlyHint: true` / `destructiveHint: false`; a tool that writes
   or deletes must say so, and needs explicit owner sign-off first.
3) Do not expose deprecated upstream endpoints as tools (see "Removed, deliberately").
4) Update `EXPECTED_TOOLS` and add cases in `tests/test_mcp_server.py`.

When implementing or changing an Action (legacy; avoid adding new ones):
1) Add/update route in `app/routes/actions.py` (or a clearly named module).
2) If the Action should be visible to ChatGPT, add its path to the right group in
   `_build_manifest()` in `app/api/tools_api.py` and list that group in
   `meta.actions_openapi_groups`. `/openapi.actions.json` is filtered from the
   live schema, so a route that is not in a listed group will not appear.
   Do NOT create a checked-in OpenAPI file — the previous one drifted to 32
   declared paths against 59 served, 6 of which did not exist, and was deleted.
   Every manifest path must be served; `tests/test_endpoint_refresh.py` enforces it.
3) Add/update tests in `tests/` that cover:
   - Happy path.
   - Common error cases.
   - Basic schema/contract checks.

---

## Dev Environment & Commands (WSL)

Typical setup:

```bash
cd ~/code/chatgpt-team
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt   # runtime-only deps live in requirements.txt
