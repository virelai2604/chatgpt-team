---
source_id: oa_agents_sdk
title: openai/openai-agents-python — the Agents SDK (Python)
category: agents_sdk
source_url: https://github.com/openai/openai-agents-python
source_ref: https://openai.github.io/openai-agents-python/
source_urls:
  - https://github.com/openai/openai-agents-python
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), README + pyproject.toml + CHANGELOG + src/agents listing read directly
pull_status: fetched
pinned_commit: d89d342c9e3b16733e5767d33ada1012cb044fd6
priority: P0
verify: the dependency floor moves with the SDK — read `openai>=…` from pyproject.toml at a commit before pinning `openai` and `openai-agents` together
---

# Agents SDK (Python)

> Provenance: `fetched` 2026-12-21 at `d89d342`. Reference only — not vendored.
> Upstream's last commit is **2026-12-21** — very actively maintained.
> This replaces a 2026-07-07 file that was **reconstructed from web search plus local
> introspection of an installed `openai-agents` 0.17.7**, because the docs site 403s
> automated fetch. It is now read from the repository itself.

An agent plans, calls tools, can hand off to specialists, and keeps state within
guardrails. Provider-agnostic: OpenAI Responses and Chat Completions, plus 100+ other
LLMs.

## Version and dependency floor — read this before pinning

| Field | Value at `d89d342` |
|---|---|
| Package | `openai-agents` |
| Version | **0.28.0** (released 2026-12-18); latest stable tags 0.26.x → 0.28.0 |
| Python | **>= 3.10** |
| **`openai` floor** | **`openai>=3.48.0,<4`** |
| v1 line | `v1.0.0-alpha.7` tagged, separate from stable |

The `openai` floor is the live fact. `OPENAI_REFERENCES.md` records it as `openai>=3.0,<4`
— true of 0.26.2, no longer true at 0.28.0, which demands **3.48.0 or newer**. This repo
pins `openai>=3.0,<4.0` and `examples/agents` pins `openai-agents>=0.21,<0.22`, so the
two are consistent *today only because the agents pin is held back*. Raising the
`openai-agents` pin past 0.28.0 requires raising the `openai` floor with it.

## Layout

```
src/agents/      agent.py, run.py, tool.py, handoffs/, guardrail.py, memory/,
                 models/, mcp/, realtime/, sandbox/, extensions/, testing/,
                 lifecycle.py, run_state.py, retry.py, repl.py
examples/        basic/, agent_patterns/, handoffs/, tools/, memory/, mcp/,
                 hosted_mcp/, realtime/, live/, voice/, sandbox/, decisions/,
                 a2a/, customer_service/, research_bot/, financial_research_agent/
docs/            agents.md, tools.md, handoffs.md, guardrails.md, sessions/,
                 human_in_the_loop.md, sandbox_agents.md, realtime/, ja/, ko/,
                 llms.txt + llms-full.txt
integration_tests/  tests/  mkdocs.yml  AGENTS.md  CLAUDE.md  PLANS.md
```

## Primitives

| Primitive | Purpose |
|---|---|
| `Agent` | name, instructions, model, tools, handoffs, guardrails |
| `@function_tool` | turn a Python function into a tool (auto JSON schema + Pydantic) |
| `FileSearchTool` / `WebSearchTool` | hosted tools (RAG / web) |
| `Runner.run` / `run_sync` / `run_streamed` | execute the agent loop |
| `handoff` | router agent delegates to specialists |
| guardrails | parallel input/output validation, fail-fast |
| sessions | persist state across turns (`src/agents/memory/`, `docs/sessions/`) |

Newer concepts the 2026-07 file predates, named in the current README: **sandbox agents**
(preconfigured with a container for long-horizon work), **realtime agents**
(`gpt-realtime-2.1`), **voice agents** (`[voice]` extra), **agents-as-tools**, **human in
the loop**, and **tracing**. Optional extras: `voice`, `redis` (Redis-backed sessions).
0.28.0 also added an optional typed **A2A** client.

## Minimal

```python
from agents import Agent, Runner, function_tool

@function_tool
def multiply(a: float, b: float) -> float:
    "Multiply two numbers."
    return a * b

agent = Agent(name="Assistant", instructions="Be helpful.", tools=[multiply])
print(Runner.run_sync(agent, "6 times 7?").final_output)
```

## Streaming

```python
result = Runner.run_streamed(agent, "…")
async for e in result.stream_events():
    if e.type == "raw_response_event" and hasattr(e.data, "delta"):
        print(e.data.delta, end="")
```

0.28.0 note: streamed runs now identify model and guardrail failures distinctly.

## In this repo

`examples/agents/relay_agent.py` (minimal) and `agent_pro.py` (FileSearchTool +
WebSearchTool + streaming) implement these. Handoffs and guardrails remain deferred.
Install: `pip install openai-agents` — pinned here at `>=0.21,<0.22`, four minor versions
behind HEAD. The v1 alpha line renames the import from `agents` to `openai_agents`; do not
move to it from stable without testing.
