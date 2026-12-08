# OpenAI Reference Pack (personal project — simple)

Everything you need, pulled from OpenAI's GitHub and developer docs. Kept simple
on purpose: single agent + function tools + file search. No guardrails/handoffs
yet (add later if the project grows).

> **Last refreshed 2026-12-08.** Versions checked against PyPI and GitHub tags;
> doc links against the refreshed summaries in
> `reference/openai/01_OpenAI_Docs_Summaries/` (developers/help.openai.com block
> automated fetch, so open links in a browser before relying on exact wording).

Python note: `openai` 3.x needs **Python 3.10+**; you run 3.12/3.13. Pinned
`openai>=3.0,<4.0` everywhere, including `examples/agents/`: `openai-agents`
0.21.0+ declares `openai>=3.0,<4`, so the old separate-virtualenv exception is gone.

| Package | Current (2026-12-08) | Repo pin |
|---|---|---|
| `openai` (Python SDK) | v3.66.0 (2026-12-07) | `>=3.0,<4.0` |
| `openai-agents` (Python) | 0.26.2 stable on PyPI; v1.0.0-alpha.5 is a GitHub tag only | `examples/agents`: `>=0.21,<0.22` |
| `openai` (Node SDK) | v7.71.0 | — |
| `@openai/agents` (JS) | v0.23.1 | — |
| `mcp` (MCP Python SDK, for `/mcp`) | 2.3.0 | `>=2.3,<3.0` |

---

## 1. Official GitHub repos

| Repo | What it is | Link |
|---|---|---|
| `openai/openai-python` | **Official Python SDK** — the client you import | https://github.com/openai/openai-python |
| `openai/openai-agents-python` | **Agents SDK** — build agents (tools, run loop) | https://github.com/openai/openai-agents-python |
| `openai/openai-cookbook` | **Examples & guides** (notebooks) | https://github.com/openai/openai-cookbook |
| `openai/plugins` | Codex plugins (successor to `openai/skills`) | https://github.com/openai/plugins |
| `openai/openai-openapi` | **OpenAPI spec** — what the relay's routes are audited against | https://github.com/openai/openai-openapi |

## 2. API Platform & Developer docs

| Resource | Use | Link |
|---|---|---|
| Platform dashboard | API keys, projects, **Vector Stores**, usage/billing | https://platform.openai.com |
| Developer docs (home) | All API guides | https://developers.openai.com |
| Quickstart | First API call | https://developers.openai.com/api/docs/quickstart |
| Models | Model ids, context, pricing | https://developers.openai.com/api/docs/models |
| Latest model guide | Which model to start from (GPT-6 family) | https://developers.openai.com/api/docs/guides/latest-model |
| Deprecations | Shutdown dates — check before pinning a model | https://developers.openai.com/api/docs/deprecations |
| Function calling | Tools/schemas | https://developers.openai.com/api/docs/guides/function-calling |
| File search (RAG) | Vector-store grounding | https://developers.openai.com/api/docs/guides/tools-file-search |
| Embeddings | text-embedding-3-* | https://developers.openai.com/api/docs/guides/embeddings |
| Agents SDK guide | Define & run agents | https://developers.openai.com/api/docs/guides/agents |
| Agents SDK (Python API ref) | Class/method reference (0.x) | https://openai.github.io/openai-agents-python/ |
| Agents SDK v1 (beta) | Codex-harness rewrite; imports move to `openai_agents` | https://openai.github.io/openai-agents-python/beta/v1/ |
| Agents API (hosted) | Server-side agents, sessions, environments — a different product from the SDK | https://developers.openai.com/api/docs/guides/agents-api/overview |
| Plugins (ChatGPT/Codex) | Replacement for Custom GPTs; this relay's `/mcp` | https://developers.openai.com/plugins/build/plugins |

## 3. Minimal Python quickstarts

**Official SDK — one call:**
```python
from openai import OpenAI
client = OpenAI()                        # reads OPENAI_API_KEY from env
r = client.responses.create(model="gpt-5.5", input="Say hi in one line.")  # relay DEFAULT_MODEL; gpt-5.1 shuts down 2027-04-01
print(r.output_text)
```

**Official SDK — embeddings:**
```python
v = client.embeddings.create(model="text-embedding-3-small", input=["hello", "world"])
print(len(v.data[0].embedding))          # 1536
```

**Agents SDK — one agent, no guardrails/handoffs** (0.x API; v1 renames the
package import to `openai_agents` and is still alpha):
```python
pip install "openai-agents>=0.21,<1"
```
```python
from agents import Agent, Runner, function_tool

@function_tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b

agent = Agent(name="Assistant", instructions="You are helpful.", tools=[multiply])
print(Runner.run_sync(agent, "What is 6 times 7?").final_output)
```

**Agents SDK — add file search (RAG) when you have a vector store:**
```python
from agents import Agent, Runner, FileSearchTool
agent = Agent(name="KB", instructions="Answer from the knowledge base.",
              tools=[FileSearchTool(vector_store_ids=["vs_..."], max_num_results=5)])
```

## 4. Cookbook notebooks most useful for this project

(GitHub path — open as `github.com/openai/openai-cookbook/blob/main/<path>`.
Checked against the cookbook's `registry.yaml` @dad23fd, 2026-12-07. Entries
marked *archived* there were dropped from this list; most used Chat Completions
or now-retired models.)

**Function calling / tools / file search**
- No live replacement yet for the archived function-calling and File Search
  notebooks — use the guides in section 2 instead.

**Embeddings (your indexing/search work)**
- `examples/Using_embeddings.ipynb`
- `examples/Semantic_text_search_using_embeddings.ipynb`
- `examples/Embedding_long_inputs.ipynb` (chunking long text)

**Agents SDK**
- `examples/agents_sdk/building_reliable_agents_memory_compaction.ipynb`
- `examples/agents_sdk/session_memory.ipynb` (short-term memory with Sessions)
- `examples/agents_sdk/agent_improvement_loop.ipynb` (traces + evals + Codex)

**Agents API (hosted)**
- `examples/agents_api/apps/data_analyst/README.md`

**Evals migration**
- `examples/evaluation/moving-from-openai-evals-to-promptfoo.md`

Dropped as archived: `How_to_call_functions_with_chat_models`,
`How_to_call_functions_for_knowledge_retrieval`,
`responses_api/responses_api_tool_orchestration`, `File_Search_Responses`,
`Question_answering_using_embeddings`, `agents_sdk/parallel_agents`,
`Build_a_coding_agent_with_GPT-5.1`.

## Retired or retiring — do not build on these

| Surface | Status (2026-12-08) | Use instead |
|---|---|---|
| Assistants API (`/assistants`, `/threads`) | Deprecated in the spec; shutdown was scheduled 2026-08-26 | Responses API + Vector Stores, or the hosted Agents API |
| Evals API / Dashboard Evals (`/evals*`) | Shut down 2026-11-30 | Promptfoo (cookbook guide above); graders (`/fine_tuning/alpha/graders/*`) are not deprecated |
| Custom GPTs + custom Actions | Retire 2026-12-11; Actions do not migrate | A plugin backed by an MCP server — this relay's `/mcp` |
| Realtime `POST /v1/realtime/sessions` | Removed from the relay (404 upstream) | Browser WebRTC with `/v1/realtime/client_secrets` |
| Models `gpt-5`, `o3` (+ mini/nano/pro) | Shut down 2026-12-11 | `gpt-5.5` or the GPT-6 family |
| Models `gpt-4o`, `gpt-4.1` (+ mini) | Shut down 2027-01-14 | as above |

## 5. Keep-it-simple path (personal project)

```
1. openai-python  → call the model / make embeddings          (you have this)
2. one Agent + @function_tool                                 (relay_agent.py)
3. add FileSearchTool once a Vector Store exists              (agent_pro.py)
4. (later, only if needed) handoffs, guardrails, sessions
```

Skip enterprise pieces (guardrails, multi-agent handoffs, governance) until the
single-agent version actually does useful work.

## Workspace Recovery And Source Hygiene

Dated status checkpoints, storage/source policies, and inventory manifests for the
OpenAI Workspace Project (see `docs/status/`, `docs/policies/`, `reference/manifests/`):

- `docs/status/openai_workspace_current_retrieval_eval_state_20260721.md`
- `docs/status/openai_workspace_post_cleanup_project_source_verification_20260721.md`
- `docs/status/source_manifest_preflight_v5_final_consistency_closure_20260813_221526.md`
- `docs/status/archive_intake_audit_20260814.md`
- `docs/policies/WRITE_TARGET_POLICY.md`
- `docs/policies/database-role-map.md`
- `docs/policies/openai_workspace_index_exclusion_policy.md`
- `docs/policies/p4_index_pointer.md`
- `reference/manifests/manifest_20260814.json`
- `reference/manifests/archive_members_20260814.json`

## OpenAI Upstream Reference Pins

Dated commit pins for referenced OpenAI upstream repositories (pointer-only; not vendored):

- `reference/openai/upstream-clone-pins-20260814.md`
- `reference/manifests/openai_upstream_pins_20260814.json`
- `reference/openai/upstream-clone-pins-20260815.md` (batch 2: sites, node, cli, evals, tiktoken, codex, python, codex-action, plugins, developers-for-claude, developers-for-cursor, retrieval-plugin)
- `reference/manifests/openai_upstream_pins_20260815.json`
- `reference/manifests/openai_upstream_pins_20261208.json` **(current)** — consolidates both
  batches into one file and refreshes every pin. 12 of the 14 repositories had moved in the
  ~4 months the earlier pins went unrefreshed; `openai/evals` and `openai/chatgpt-retrieval-plugin`
  were unchanged because upstream is dormant, not because verification failed.

## OpenAI Skills & Plugins Resource Pack

Reconciled, pointer-only index of Skills/Plugins, Agents SDK docs, and the Agent
Skills standard. Corrects the deprecated-`openai/skills` claim (skills are now
shipped as Codex plugins via `openai/plugins`):

- `reference/openai/openai-skills-plugins-resource-pack-20260725.md`
