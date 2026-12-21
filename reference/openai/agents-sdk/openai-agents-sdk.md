---
source_id: oa_agents_sdk
title: openai/openai-agents-python — Agents SDK (Python), v0 stable + v1 alpha
category: agents_sdk
source_urls:
  - https://github.com/openai/openai-agents-python
  - https://pypi.org/pypi/openai-agents/json
source_ref: https://openai.github.io/openai-agents-python/
priority: P0
retrieved_at: 2026-12-21
pinned_commit: d89d342c9e3b16733e5767d33ada1012cb044fd6
fetch_method: blobless clone of main (--depth 50 --filter=blob:none) plus tag v1.0.0-alpha.7 (cd4bbb4, 2026-12-14); README, CHANGELOG.md, pyproject.toml, MIGRATION.md (alpha tag) read locally; PyPI JSON. openai.github.io docs not fetched.
pull_status: fetched
verify: v1 is alpha and ships as GitHub release wheels, not PyPI. Re-check MIGRATION.md before any port
---

# Agents SDK (Python)

> Provenance: `fetched` 2026-12-21. `main` at `d89d342` (last commit 2026-12-21) is the
> **v0 line**. The previous version of this file was reconstructed from 0.17.7 (2026-07-07),
> with no commit pin. Reference only, not vendored.

## Two lines, one package name

| | v0 (stable, `main`) | v1 (alpha, tag `v1.0.0-alpha.7`) |
|---|---|---|
| Version | **0.28.0** (PyPI, 2026-12-18) | `1.0.0a7` (2026-12-14) |
| Install | `pip install openai-agents` | wheels from the GitHub release only. `pip install openai-agents` still gives v0 |
| Import | `from agents import ...` | `from openai_agents import ...` (Codex loop) or `openai_agents.classic` (v0 loop) |
| Loop | Python `Runner` | embedded **Codex** runtime (`openai-codex-cli-bin`), maturin/Rust build |
| Deps | `openai>=3.48,<4`, `mcp>=1.30,<3`, `httpx2`, Python >=3.10 | `openai>=3.0,<4`, same MCP floor |

**v1 breaking change** (MIGRATION.md): the distribution name stays `openai-agents`, but
imports move from `agents` to `openai_agents`, with **no `agents` alias**. Mechanical port:
`from agents import Agent, Runner` becomes `from openai_agents.classic import Agent, Runner`.
Realtime moves to `openai_agents.realtime`, and `RealtimeRunner` is dropped. The Codex-loop API
is different (`await Agent(model=...).run(prompt)` returning `result.output_text`, with tools
via `openai_agents.codex.function_tool`). Classic receives only major-bug and security fixes
during v1.x. Upstream advises keeping v0 locks and porting one workflow at a time in a
separate venv.

## v0 primitives (unchanged API shape)

`Agent`, `@function_tool`, hosted tools (`FileSearchTool`, `WebSearchTool`), `Runner.run` /
`run_sync` / `run_streamed`, handoffs, guardrails, sessions, tracing, plus sandbox agents,
realtime/voice, and MCP servers (Streamable HTTP).

```python
from agents import Agent, Runner
print(Runner.run_sync(Agent(name="A", instructions="Be brief."), "Hi").final_output)
```

0.22–0.28 changes (no entries marked breaking in CHANGELOG): MCP annotations exposed on
converted tools, opt-in renewal of expired Streamable HTTP MCP sessions, per-agent approval
for local MCP calls, a typed A2A client (0.28), and the Runloop sandbox provider removed.

## In this repo

- `examples/agents/` (`relay_agent.py`, `agent_pro.py`, `agent_server.py`) uses v0
  `from agents import ...` and pins **`openai-agents>=0.21,<0.22`**, seven minors behind
  0.28.0. The `openai>=3.0,<4` pin is still compatible, but 0.28 needs `openai>=3.48`.
- The relay itself does not depend on this SDK. Stay on v0 (`agents`). Do not move the
  examples to v1 until it leaves alpha and is published on PyPI.
- The SDK's MCP client could exercise the relay's `/mcp` with a `RELAY_KEY` bearer token.
  This has not been tried.
