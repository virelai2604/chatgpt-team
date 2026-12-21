---
source_id: oa_docs_agents_sdk
title: Agents SDK
category: openai_docs
source_urls:
  - https://github.com/openai/openai-agents-python
  - https://raw.githubusercontent.com/openai/openai-agents-python/v0.26.2/README.md
  - https://github.com/openai/openai-agents-python/blob/v1.0.0-alpha.5/MIGRATION.md
  - https://openai.github.io/openai-agents-python/beta/v1/
  - https://pypi.org/project/openai-agents/
  - https://github.com/openai/openai-agents-js
  - https://github.com/openai/openai-openapi
  - https://developers.openai.com/api/docs/guides/agents-api/overview
fetched: 2026-12-21
fetch_method: openai-agents-python — tag list via git ls-remote; v0.26.2 README + src/agents/__init__.py (raw); v1.0.0-alpha.5 (commit 3536410) blobless clone for README, MIGRATION.md, pyproject.toml, docs/v1/*, native/codex/README.md; PyPI JSON API for released versions. openai-agents-js tags via git ls-remote (@openai/agents@0.23.1). Hosted Agents API from openai-openapi master @21ddab3 (all /agents* operations + request schemas, parsed with python-yaml). developers.openai.com guides are linked from those sources but blocked to fetch here. · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: pip install "openai-agents==0.26.2" && python -c "from agents import Agent, Runner, function_tool, FileSearchTool, WebSearchTool, handoff, SQLiteSession; print('ok')"  # v0 stable; v1 alpha installs only from GitHub release wheels and imports from openai_agents
---

# Agents SDK

> Provenance: SDK facts are from `openai-agents-python` tags `v0.26.2` (latest on PyPI, 2026-12-01) and `v1.0.0-alpha.5` (GitHub tag, 2026-12-07; **not on PyPI**), read 2026-12-08. The hosted Agents API section is from `openai-openapi` @`21ddab3`; none of `/agents*` existed in the July baseline spec.

> **Update 2026-12-21:**
> - Python `openai-agents` stable is now **0.28.0** (PyPI, 2026-12-18). The v1 line is at **v1.0.0-alpha.7** (GitHub tag only).
> - JS `@openai/agents` is **0.24.0**.
> - Hosted Agents API (spec @84a02f9) gained **outcome evaluations**: `GET /agents/sessions/{session_id}/outcomes/{outcome_id}/evaluations` (+ `/{evaluation_id}`), listed in turn order including pending ones.
> - `examples/agents` still pins `openai-agents>=0.21,<0.22`. Bumping it needs a test run first.

## What it is
Two OpenAI agent surfaces now exist, and since July they have diverged:

1. **Agents SDK (client library, your process runs the loop)** — `openai-agents` (Python, import `agents` in v0 / `openai_agents` in v1) and `@openai/agents` (JS/TS, latest tag `0.23.1`).
2. **Agents API (hosted, OpenAI runs the loop)** — new REST surface under `/v1/agents/*` (see below). The v1 SDK docs state the split: "Use the Agents API for an OpenAI-hosted loop and managed sessions. Use the Responses API to call a model directly or build your own loop."

Versions confirmed 2026-12-08:
- **Stable v0: 0.26.2** on PyPI, `requires_python >=3.10` (was 0.18.2 in July; 0.19 → 0.26 shipped Aug–Dec 2026).
- **v1 alpha: 1.0.0a5** (`v1.0.0-alpha.1…5` tags). Distribution name stays `openai-agents`, but "a plain `pip install openai-agents` can install v0"; v1 installs from GitHub release wheels (README at alpha.5 still links the alpha.4 wheels). Python 3.10–3.14, 64-bit CPython only.

## v1 alpha: what changed (from README + MIGRATION.md @ v1.0.0-alpha.5)
- **New default runtime = the Codex harness.** pyproject description: "OpenAI Agents SDK with the Codex agent loop"; built with maturin and depends on `openai-codex-cli-bin==0.172.0` (the embedded Codex runtime), `openai>=3.0.0,<4`, `httpx2`, `websockets`, `mcp`.
- **Import root renamed:** `agents` → `openai_agents`; "The wheel has no `agents` alias."
- **Codex API:** `from openai_agents import Agent, codex`; tools via `@codex.function_tool`; `await agent.run(task)` → `result.output_text`; `agent.stream()`, `agent.session()`. Codex `Runner` and the `name` argument are deprecated. Custom `instructions` *replace* the Codex base prompt (use `instructions_mode="codex"` to append, as alpha.3 did).
- **v0 code moves to "Classic":** `from openai_agents.classic import Agent, Runner, function_tool` (keeps `Runner.run`, `result.final_output`, guardrails, handoffs, `output_type`, sessions). `SandboxAgent` → `openai_agents.classic.sandbox`; `VoicePipeline` → `openai_agents.classic.voice`; `RealtimeAgent` → `openai_agents.realtime` (`RealtimeRunner` deprecated; use `async with agent.start()`). Classic during v1.x gets "major bugs and security fixes" only.
- **Not carried into Codex:** typed `output_type` (validate in Python instead), guardrails/handoffs (stay on Classic), Classic trace records. Codex has its own tools, config and telemetry; Codex sends its own model requests (model adapters like LiteLLM stay on Classic).
- **Custom endpoint:** Codex runtime reads `OPENAI_BASE_URL` + `OPENAI_API_KEY` process-wide — "If you host your own Responses-compatible endpoint, set `OPENAI_BASE_URL`…". There is no per-agent `set_default_openai_client` equivalent documented for Codex.

## Core primitives (v0 stable, 0.26.2)
Exported from top-level `agents` (`src/agents/__init__.py` @ v0.26.2): `Agent`, `Runner` (`run` / `run_sync` / `run_streamed`), `function_tool`, `handoff`, guardrails, `Session` / `SQLiteSession` / `OpenAIConversationsSession` / `OpenAIResponsesCompactionSession`, tracing, hooks. Hosted tools: `FileSearchTool`, `WebSearchTool`, `CodeInterpreterTool`, `ComputerTool`, `ImageGenerationTool`, plus **`ShellTool`, `ApplyPatchTool`, `ToolSearchTool`** (not listed in July). README core concepts add sandbox agents, realtime agents (`gpt-realtime-2.1`), voice agents, human-in-the-loop.

## Minimal examples
v0 (unchanged):
```python
from agents import Agent, Runner
agent = Agent(name="Assistant", instructions="You are a helpful assistant")
print(Runner.run_sync(agent, "Write a haiku about recursion.").final_output)
```
v1 alpha (Codex harness, from README):
```python
import asyncio, os
from openai_agents import Agent, codex

@codex.function_tool
def open_slots(person: str) -> list[str]:
    """List today's free times in UTC."""
    return {"Ana": ["10:00", "11:00"], "Ben": ["11:00", "14:00"]}[person.title()]

agent = Agent(model=os.environ["OPENAI_MODEL"], tools=[open_slots])
print(asyncio.run(agent.run("When can Ana and Ben both meet?")).output_text)
```

## Hosted Agents API (/v1/agents/*) — from openai-openapi @21ddab3
New since July: 62 operations, tag `Agents`, no beta header on the paths (but `POST /agents/environments` "Requires access to the prewarming beta"). Resource groups:

| Resource | Paths (ops) | Notes from spec |
|---|---|---|
| Agents | `/agents`, `/agents/{agent_id}` (list/create/get/update/delete) | `CreateAgentParams`: `model` (required), `instructions` (appended to default base instructions), `tools`, `reasoning`, `text`, `service_tier`, `multi_agent` `{enabled, max_concurrent_subagents=6}`, `compaction`, `experimental`, `name`, `metadata`. "Creates a reusable agent without storing credentials." |
| Agent tools | (in `tools[]`) | `function`, `tool_search`, `programmatic_tool_calling`, `mcp`, `web_search`, `computer_use`, `automations`, `memory`, `history`. Max 3 MiB of tool JSON. **No `file_search` type** in the persisted-agent tool list. |
| Sessions | `/agents/sessions[/{id}]` + `/turns[/{turn_id}[/items]]`, `/items`, `/events` (GET stream / POST input), `/artifacts[/{id}[/content]]`, `/traces`, `/subagents[/{id}[/items\|/turns…]]` | `CreateAgentSessionParams`: `environment` (required; `none` \| `openai_hosted` \| `self_hosted`), `agent_id` and/or inline `agent`, `input`, `stream`, `review` (`none`\|`auto_review`), `spend_control.limit` (USD cents), `vault_ids`, `access_programs`, `prompt_cache_options`. Input events: `agent.session.input.{message,tool_result,cancel,mcp_approval_request_result,computer_use_approval_request_result}`. |
| Environments | `/agents/environments[/{id}[/files]]`, `/agents/environments/templates[/{id}]` | Hosted env: `packages`, `setup_commands` (bodies never returned), `network`, `desktop`, `env`, `skills` (by ID or inline ZIP), `plugins` (inline ZIP), `files`, `container_size`, `environment_template_id`. Self-hosted: `workspace_directory`, `capability_directories`. |
| Memory / history | `/agents/memory_stores[/{id}[/notes[/{note_id}]]]`, `/agents/history_stores[/{id}[/sessions]]` | Memory notes are `{path, content}`. |
| Automations | `/agents/automations[/{id}[/pause\|/resume\|/invocations[/{id}]]]` | `periodic` (5-field cron `expression` + IANA `timezone`) or `once` (`run_at` unix seconds); created active, not invoked immediately. |

Related new top-level APIs referenced by sessions: `/vaults` + `/vaults/{id}/credentials` (credentials for agent sessions), `/skills` (versioned skills, existed in July). Separately, `POST /responses?beta=true` with `openai-beta: responses_multi_agent=v1` runs server-hosted subagents inside a single Response (see `06-responses-api.md`).

**Relation to the SDK:** the SDK (v0 Classic or v1 Codex) runs the loop in *your* process and calls `/v1/responses`; the Agents API runs the loop on OpenAI with server-side sessions, environments, memory and schedules. The v1 Codex README also mentions a self-hosted sandbox mode where "your executor runs commands on your infrastructure while OpenAI continues to run the loop". No SDK helper that wraps `/v1/agents/*` was found in either Python tag.

## Relevance to this repo (examples/agents/*; base_url = ai.lafiel.me/v1)
- `examples/agents/requirements.txt` now pins **`openai-agents>=0.21,<0.22`** (not `<0.18` as July said) with `openai>=3.0,<4.0`. Latest stable is 0.26.2; bump the upper bound when needed. Do **not** move to v1 alpha casually: `from agents import …` breaks (`openai_agents`), and wheels are GitHub-only.
- `relay_agent.py` uses `set_default_openai_client(AsyncOpenAI(base_url=RELAY_BASE_URL, api_key=RELAY_KEY))` — valid on v0 / Classic. Under v1 Codex the equivalent is process-wide `OPENAI_BASE_URL=https://ai.lafiel.me/v1` + `OPENAI_API_KEY=<relay key>`, and the relay must then serve whatever Responses features Codex uses (compaction, reasoning carry-over) — **untested**.
- `agent_pro.py` (`FileSearchTool`, `WebSearchTool`, `Runner.run_streamed`) and `agent_server.py` are v0-API code and keep working on 0.21.x–0.26.x.
- The relay does **not** forward `/v1/agents/*` (no route in `app/routes/`, not in `app/routes/proxy.py` allowlist). Using the hosted Agents API through the relay would need new pass-through routes and a decision on whether they belong in `actions_openapi_groups` (automations/environments have side effects — see AGENTS.md "no hidden side effects").

## Verify / TODO
- Re-check whether v1 lands on PyPI (currently only 0.x releases) and whether the README wheel links move past alpha.4.
- Hosted Agents API guides (`developers.openai.com/api/docs/guides/agents-api/*`) are linked from spec/README but blocked here — availability, pricing and GA/beta status are **unverified**.
- Confirm whether `file_search` is reachable from hosted agents via another route (e.g. MCP) — the spec's persisted tool list omits it.
- JS SDK (`@openai/agents@0.23.1`) not read beyond the tag.
