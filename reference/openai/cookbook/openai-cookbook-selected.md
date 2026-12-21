---
source_id: gh_openai_cookbook
title: openai/openai-cookbook — registry state and the entries still live
category: cookbook_selected
source_urls:
  - https://github.com/openai/openai-cookbook
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), registry.yaml parsed and examples/ listed directly
pull_status: fetched
source_url: https://github.com/openai/openai-cookbook
pinned_commit: e072c7cf5ba84d0a63ca509ecb797e194715c4e9
priority: P1
verify: check `archived:` in registry.yaml before building on any notebook — a file existing under examples/ says nothing about whether it is still endorsed
---

# openai/openai-cookbook — registry state

> Provenance: `fetched` 2026-12-21 at `e072c7c`. Reference only — not vendored.
> Upstream's last commit is **2026-12-17** — actively maintained.
> Replaces a 2026-07-16 snapshot built by WebFetch of four individual notebooks.

## What it is

Official OpenAI example code and guides, Python-first, navigable at
`cookbook.openai.com`. MIT-licensed. Every example is indexed in **`registry.yaml`**
(3954 lines) with `title`, `path`, `date`, `authors`, `tags`, and — the field that
matters — `archived`.

```
registry.yaml   the index: 329 entries
examples/       123 top-level entries + subtrees (agents_sdk/, agents_api/,
                responses_api/, evaluation/, vector_databases/, audio/, codex/,
                gpt-5/, multimodal/, partners/, chatgpt/, skills_in_api.ipynb)
articles/       prose guides
authors.yaml  images/  AGENTS.md  CONTRIBUTING.md
```

## The headline fact: most of the cookbook is archived

**204 of 329 registry entries (62%) carry `archived`. Only 125 are live.** Archived
entries keep their files under `examples/` — the file existing on disk is not evidence
that it is current. `registry.yaml` is the only authority.

### Every notebook the previous snapshot was built on is now archived

The 2026-07-16 file curated four notebooks as "the four tracks this repo cares about."
At `e072c7c`, all four are archived:

| Entry | Registry date | Status |
|---|---|---|
| `examples/File_Search_Responses.ipynb` | 2025-03-11 | **archived** |
| `examples/responses_api/responses_example.ipynb` | 2025-03-11 | **archived** |
| `examples/agents_sdk/parallel_agents.ipynb` | 2025-05-01 | **archived** |
| `examples/evaluation/use-cases/responses-evaluation.ipynb` | 2025-05-13 | **archived** |

That is the whole substance of the previous file. The *techniques* it distilled are not
thereby wrong — hosted vector store + `file_search`, `previous_response_id` for
server-side state, `asyncio.gather` fan-out and `.as_tool()`, logs-as-eval-dataset — but
the code is not a current template, and the model IDs in it (`gpt-4o-mini`, `o3`,
`gpt-4.1-mini`) are retired or retiring. Treat the old distillations as history. The
deprecation banner that file carried for the Evals API was right and has since completed:
the hosted Evals platform **shut down 2026-11-30**.

`OPENAI_REFERENCES.md` already dropped these as archived at the 2026-12-08 refresh; this
file now agrees with it instead of contradicting it.

## Live entries relevant to this relay (read from `registry.yaml` at this commit)

**Agents SDK** — `examples/agents_sdk/`
- `building_reliable_agents_memory_compaction.ipynb` (2026-05-01) — the closest live
  analogue to anything `/v1/responses/compact` would need
- `session_memory.ipynb` (2025-09-09) — short-term memory with Sessions
- `agent_improvement_loop.ipynb` (2026-05-12) — traces + evals + Codex
- `context_personalization.ipynb` (2026-01-05)
- `security_scanners_with_agents_sdk.ipynb` (2026-08-05)
- `migrate-from-claude-agent-sdk/README.md` (2026-05-07)
- `deployment_manager/README.md` (2026-05-05)
- `sandboxed-code-migration/`, `computer_use_with_daytona/`

**Agents API (hosted — a different product from the SDK)** — `examples/agents_api/`
- `apps/data_analyst/README.md`, `apps/slack_bot/`, `apps/sev_bot/` (all 2026-09-10)
- `sandboxes/aws/README.md` (2026-09-29), `sandboxes/databricks/README.md` (2026-10-23)

**Evals** — the `use-cases/` family is gone from the live set. What remains:
- `examples/evaluation/moving-from-openai-evals-to-promptfoo.md` (2026-06-03) — the named
  migration path now that the hosted Evals API is gone
- `examples/partners/macro_evals_for_agentic_systems/` (2026-05-19),
  `examples/multimodal/image_evals.ipynb`, `examples/Realtime_eval_guide.ipynb`,
  `examples/audio/voice_agent_evaluation.md`

**Embeddings / retrieval** — still live, and old: `examples/Using_embeddings.ipynb` and
`Semantic_text_search_using_embeddings.ipynb` (both 2022-03-10),
`Embedding_long_inputs.ipynb` (2023-01-18), and the large `examples/vector_databases/`
tree (mostly 2023). Live, but dated — these predate the Responses API entirely.

**Other live entries worth knowing**: `examples/skills_in_api.ipynb` (2026-02-10),
`examples/agent_optimization/optimizing_agents_for_cost_and_quality.ipynb` (2026-09-14),
`articles/per_run_spending_controller_responses_api.md` (2026-08-17),
`examples/chatgpt/workspace_agents/workspace-agents-api-trigger.ipynb` (2026-06-18, see
`workspace-agents/workspace-agent-trigger-runs.md`), and the `examples/codex/` set.

## Relevance to this repo (ChatGPT Team Relay / BIFL)

- There is **no live File Search notebook**. The hosted-vector-store pattern for
  `bifl.search`/`fetch` now has to come from the docs guide
  (`developers.openai.com/api/docs/guides/tools-file-search`, summarised under
  `01_OpenAI_Docs_Summaries/07-file-search.md`), not from the cookbook.
- There is **no live plain Responses API notebook** either; the archived one was the
  introduction. The live Responses-adjacent material is the spending-controller article
  and the Agents API apps.
- For compaction, `building_reliable_agents_memory_compaction.ipynb` is the one to read.
- For grading, go to the Promptfoo migration guide. Do not build against `client.evals.*`.

## Verify before use

Re-read `registry.yaml` for the `archived` flag, and re-pull the specific `.ipynb`, before
implementing anything from it. Notebooks pin model IDs and tool schemas that move, and —
as this refresh showed — an entry can be archived while the file stays exactly where it was.
