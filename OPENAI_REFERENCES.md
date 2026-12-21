# OpenAI Reference Pack (personal project — simple)

Everything you need, pulled from OpenAI's GitHub and developer docs. Kept simple
on purpose: single agent + function tools + file search. No guardrails/handoffs
yet (add later if the project grows).

> **Last refreshed 2026-12-21.** Versions checked against PyPI and GitHub tags;
> doc links against the refreshed summaries in
> `reference/openai/01_OpenAI_Docs_Summaries/` (developers/help.openai.com block
> automated fetch, so open links in a browser before relying on exact wording).

Python note: `openai` 3.x needs **Python 3.10+**; you run 3.12/3.13. Pinned
`openai>=3.0,<4.0` everywhere, including `examples/agents/`: `openai-agents`
0.21.0+ declares `openai>=3.0,<4`, so the old separate-virtualenv exception is gone.

### SDK status (checked on PyPI and GitHub tags, 2026-12-21)

**OpenAI Python SDK (`openai`)**
- Current release: **3.74.1**, published 2026-12-18 (3.66.0 was current at the 2026-12-08 refresh).
- Python: >=3.10. Repo pin: `>=3.0,<4.0`.

**OpenAI Agents SDK, Python (`openai-agents`)**
- Current stable release: **0.28.0**, published 2026-12-18. Python >=3.10; requires `openai>=3.48,<4`.
- `1.0.0-alpha.*` (now alpha.7) exists separately as GitHub tags. Do not move to it from stable without testing: v1 changes the import from `agents` to `openai_agents`.
- Repo pin in `examples/agents`: `>=0.21,<0.22`.

**Other SDKs**

| Package | Current | Repo pin |
|---|---|---|
| `openai` (Node SDK) | v7.80.0 | — |
| `@openai/agents` (JS) | v0.24.0 | — |
| `mcp` (MCP Python SDK, used by `/mcp`) | 2.4.0 (2026-12-18) | `>=2.3,<3.0` |

> Notes from the 2026-12-21 clone sweep (#89): `openai-node` 7.x requires **Node.js >= 22**
> (`engines.node`). `openai-agents` 0.28.0 declares **`openai>=3.48.0,<4`**; the
> `examples/agents` pin of `>=0.21,<0.22` is what keeps this repo's `openai>=3.0,<4.0`
> consistent, so raise both together or neither. Also current: `openai-cli` v1.66.1,
> `tiktoken` 0.14.0 (no `gpt-6` model mapping yet), Codex CLI `rust-v0.179.0`.

---

> **2026-12-22 reference reconciliation:** see the [pinned official repository inventory and engineering lessons](reference/openai/upstream-reference-review-20261222.md). This is a documentation-only review, not a dependency upgrade, production capability claim, or corpus refresh. Earlier narrative claims require current authoritative verification before operational use.

## 1. Official GitHub repos

| Repo | What it is | Link |
|---|---|---|
| `openai/openai-python` | **Official Python SDK** — the client you import | https://github.com/openai/openai-python |
| `openai/openai-agents-python` | **Agents SDK** — build agents (tools, run loop) | https://github.com/openai/openai-agents-python |
| `openai/openai-cookbook` | **Examples & guides** (notebooks) | https://github.com/openai/openai-cookbook |
| `openai/plugins` | Codex plugins (successor to `openai/skills`) | https://github.com/openai/plugins |
| `openai/openai-openapi` | **OpenAPI spec** — what the relay's routes are audited against | https://github.com/openai/openai-openapi |

In-repo snapshots of these (pointer-only, provenance-stamped, refreshed 2026-12-21
from shallow clones):

- `reference/openai/github-openai/openai-python.md`
- `reference/openai/agents-sdk/openai-agents-sdk.md`
- `reference/openai/node-sdk/openai-node.md`
- `reference/openai/cookbook/openai-cookbook-selected.md`
- `reference/openai/github-openai/openai-openapi.md` — the publication point for the
  OpenAPI document, and the measured comparison against the copies inside
  `openai-python` (272 vs 267 paths) and `openai-cli` (249)
- `reference/openai/github-openai/codex.md`, `openai-cli.md`, `tiktoken.md`
- `reference/openai/github-openai/evals.md` — **dormant upstream since 2026-04-14**
- `reference/openai/github-openai/openai-quickstart-python.md` — **dormant upstream
  since 2024-02-29**; Assistants-API-era examples, kept as a record, not a template

## 2. API Platform & Developer docs

| Resource | Use | Link |
|---|---|---|
| Platform dashboard | API keys, projects, **Vector Stores**, usage/billing | https://platform.openai.com |
| Developer docs (home) | All API guides | https://developers.openai.com |
| Quickstart | First API call | https://developers.openai.com/api/docs/quickstart |
| Models | Model ids, context, pricing | https://developers.openai.com/api/docs/models |
| Model selection | Choosing between model tiers | https://developers.openai.com/api/docs/guides/model-selection |
| Latest model guide | GPT-6 family; flagship `gpt-6.2-astra` | https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra |
| Deprecations | Shutdown dates — check before pinning a model | https://developers.openai.com/api/docs/deprecations |
| Function calling | Tools/schemas | https://developers.openai.com/api/docs/guides/function-calling |
| File search (RAG) | Vector-store grounding | https://developers.openai.com/api/docs/guides/tools-file-search |
| Embeddings | text-embedding-3-* | https://developers.openai.com/api/docs/guides/embeddings |
| Agents SDK guide | Define & run agents | https://developers.openai.com/api/docs/guides/agents/sdk |
| Agents SDK quickstart | First agent | https://developers.openai.com/api/docs/guides/agents/quickstart |
| Agents SDK (Python API ref) | Class/method reference (0.x) | https://openai.github.io/openai-agents-python/ |
| Agents SDK v1 (beta) | Codex-harness rewrite; imports move to `openai_agents` | https://openai.github.io/openai-agents-python/beta/v1/ |
| Agents API (hosted) | Server-side agents, sessions, environments — a different product from the SDK | https://developers.openai.com/api/docs/guides/agents-api/overview |
| Plugins (ChatGPT/Codex) | Replacement for Custom GPTs; this relay's `/mcp` | https://developers.openai.com/plugins/build/plugins |

## 3. Minimal Python quickstarts

**Official SDK — one call:**
```python
from openai import OpenAI

client = OpenAI()  # reads OPENAI_API_KEY from env

response = client.responses.create(
    model="gpt-6.2-sol",  # current balanced model; gpt-5.1 shuts down 2027-04-01
    input="Say hi in one line.",
)

print(response.output_text)
```

The relay's effective `DEFAULT_MODEL` is deployment configuration, not an upstream SDK fact. Check the authorized runtime settings separately; this reference review does not change the model or environment.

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

## Important platform retirements

### Assistants API

The Assistants API was sunset on 2026-08-26 and is no longer available. Use the
Responses API and current agent tooling. The `/assistants` and `/threads` paths
are still in `openai-openapi` @21ddab3, marked `deprecated: true`.

### OpenAI Evals

The hosted OpenAI Evals API and dashboard shut down on 2026-11-30. Do not build
new project automation against the retired Evals API.

Migration references:
- https://developers.openai.com/api/docs/guides/evals
- `examples/evaluation/moving-from-openai-evals-to-promptfoo.md` in the cookbook. The spec's deprecation notice names Promptfoo as the replacement.

### Retired or retiring — summary

| Surface | Status (2026-12-21) | Use instead |
|---|---|---|
| Assistants API (`/assistants`, `/threads`) | Sunset 2026-08-26; no longer available | Responses API + Vector Stores, or the hosted Agents API |
| Evals API / Dashboard Evals (`/evals*`) | Shut down 2026-11-30 | Promptfoo (cookbook guide above) or pytest assertions. The graders endpoints were deprecated with fine-tuning (below) |
| Custom GPTs + custom Actions | Retired 2026-12-11; Actions did not migrate | A plugin backed by an MCP server — this relay's `/mcp` |
| Realtime `POST /v1/realtime/sessions` | Removed from the relay (404 upstream) | Browser WebRTC with `/v1/realtime/client_secrets` |
| Models `gpt-5`, `o3` (+ mini/nano/pro) | Shut down 2026-12-11 | `gpt-5.5` or the GPT-6 family |
| Models `gpt-4o`, `gpt-4.1` (+ mini) | Shut down 2027-01-14 | as above |
| Self-serve fine-tuning (`/fine_tuning/*`, incl. graders) | Shut down 2026-12-15; existing fine-tuned models serve until their base model shuts down | No direct replacement named |
| Videos API + Sora models (`/videos*`, `sora-2*`) | Shut down 2026-09-24 | None. The relay still serves `/v1/videos*`, marked deprecated |
| Image models `gpt-image-1` / `-1.5` / `-1-mini`; `gpt-image-2` | Shut down 2026-10-23 / 2026-12-01; `gpt-image-2` on 2027-02-10 | `gpt-image-2.6-sunburst` or `-flare` |
| Legacy `POST /completions` | Base models shut down 2026-09-28 | Responses API |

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

## OpenAI API Surface Delta

Machine-checked diff of the official OpenAPI document between pinned commits —
the companion to the docs summaries, which are written from the docs pages:

- `reference/openai/api-surface-delta-20260815-to-20261208.md` — +76 paths, 0 removed,
  7 new endpoint groups (`/agents` alone has 37 paths), and 8 newly deprecated paths,
  one of which (`/v1/images/variations`) the relay served until it was removed in 2026-12.

Reproduce with `scripts/audit_upstream_paths.py <path-to-openapi.transformed.yml>`.

## OpenAI Upstream Reference Pins

Dated commit pins for referenced OpenAI upstream repositories (pointer-only; not vendored):

- `reference/openai/upstream-clone-pins-20260814.md`
- `reference/manifests/openai_upstream_pins_20260814.json`
- `reference/openai/upstream-clone-pins-20260815.md` (batch 2: sites, node, cli, evals, tiktoken, codex, python, codex-action, plugins, developers-for-claude, developers-for-cursor, retrieval-plugin)
- `reference/manifests/openai_upstream_pins_20260815.json`
- `reference/manifests/openai_upstream_pins_20261208.json` — consolidates both
  batches into one file and refreshes every pin. 12 of the 14 repositories had moved in the
  ~4 months the earlier pins went unrefreshed; `openai/evals` and `openai/chatgpt-retrieval-plugin`
  were unchanged because upstream is dormant, not because verification failed.
  **Refreshed in place 2026-12-21** by the reference sweep: first pins added for
  `openai/openai-openapi` and `openai/openai-quickstart-python` (16 repos now), and
  8 pins re-verified by clone — `openai-cookbook`, `openai-agents-python`,
  `openai-node`, `openai-cli`, `codex` and `openai-python` had all moved in 13 days;
  `evals` and `tiktoken` had not. Per-repo `verified_at` says which pins that sweep
  re-verified and which still date from 2026-12-08.
  Companion API diff for 2026-12-08 → 2026-12-21:
  `reference/openai/api-surface-delta-20261208-to-20261221.md`.

## OpenAI Skills & Plugins Resource Pack

Reconciled, pointer-only index of Skills/Plugins, Agents SDK docs, and the Agent
Skills standard. Corrects the deprecated-`openai/skills` claim (skills are now
shipped as Codex plugins via `openai/plugins`):

- `reference/openai/openai-skills-plugins-resource-pack-20260725.md`
