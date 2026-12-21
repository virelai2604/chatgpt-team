---
source_id: gh_openai_cookbook
title: openai/openai-cookbook — curated live entries (Responses / embeddings / Agents SDK / MCP plugins / Promptfoo)
category: cookbook_selected
source_urls:
  - https://github.com/openai/openai-cookbook
  - https://raw.githubusercontent.com/openai/openai-cookbook/main/registry.yaml
retrieved_at: 2026-12-21
pinned_commit: e072c7cf5ba84d0a63ca509ecb797e194715c4e9
fetch_method: sparse blobless clone (--depth 50 --filter=blob:none --sparse); registry.yaml parsed with python3 -I (archived flags, tags, paths); intro cells of the listed notebooks read via git show; existence of every listed path checked at HEAD
pull_status: fetched
verify: notebooks pin model IDs and tool schemas that move. Re-pull the specific file before building against it and re-check `archived:` in registry.yaml
---

# openai/openai-cookbook — curated live entries

> Provenance: `fetched` 2026-12-21 at `e072c7c` (last commit 2026-12-17). 23 commits since
> `dad23fd` (2026-12-07, used by the docs-summary refresh). The previous version of this
> file (2026-07-16) had no commit pin. Paths only. Nothing is copied.

Official OpenAI examples (MIT), indexed by `registry.yaml` and published at
`developers.openai.com/cookbook`. **Active.** The registry holds 329 entries, of which
**204 are `archived: true`**. Archived files stay in the tree but are no longer listed or
maintained, so always check the flag.

## Change since the last pull: all four previously selected notebooks are archived

| Previously selected | Status at `e072c7c` |
|---|---|
| `examples/File_Search_Responses.ipynb` | archived |
| `examples/responses_api/responses_example.ipynb` | archived |
| `examples/agents_sdk/parallel_agents.ipynb` | archived |
| `examples/evaluation/use-cases/responses-evaluation.ipynb` (Evals API) | archived |

Also archived: `responses_api_tool_orchestration.ipynb`, `reasoning_items.ipynb`,
`agents_sdk/evaluate_agents.ipynb`, `deep_research_api/introduction_to_deep_research_api_agents.ipynb`,
and `evaluation/Building_resilient_prompts_using_an_evaluation_flywheel.md`.
**No live entry covers file search or vector stores** with the Responses API. For BIFL's
`file_search` pattern, use the openai-python SDK and the API reference, not the cookbook.

## Live entries worth knowing (all `archived` unset, all present at HEAD)

**Responses API**
- `articles/per_run_spending_controller_responses_api.md` (2026-08-17): per-run token and
  cost budget around `responses.create`. This is the closest live match to the relay's
  "budget per relay key" idea.
- `examples/skills_in_api.ipynb` (2026-02-10): hosted skills with the shell tool (uses `gpt-6.3-astra`).
- `examples/gpt-5/codex_prompting_guide.ipynb` (2026-02-25): Responses API with compaction.

**Embeddings** (old but still live; models in them are dated)
- `examples/Using_embeddings.ipynb`, `examples/Semantic_text_search_using_embeddings.ipynb`,
  `examples/Embedding_long_inputs.ipynb` (chunking with tiktoken).

**Agents SDK** (all use v0 `from agents import ...`, see `agents-sdk/openai-agents-sdk.md`)
- `examples/agents_sdk/session_memory.ipynb`: sessions and short-term memory.
- `examples/agents_sdk/building_reliable_agents_memory_compaction.ipynb` (2026-05-01): memory,
  compaction and sandbox.
- `examples/agents_sdk/agent_improvement_loop.ipynb` (2026-05-12): traces to Promptfoo evals to Codex.

**MCP / ChatGPT plugins**
- `examples/partners/AWS/chatgpt_agents_sdk_aws_agentcore_cookbook/notebooks/chatgpt_agents_sdk_aws_agentcore_cookbook.ipynb`
  (2026-09-03): a ChatGPT plugin exposing **read-only** MCP tools and connecting a private tool
  server through "OpenAI Secure MCP Tunnel", with a widget and evals. It is the nearest
  architecture to the relay's `/mcp`.
- `examples/partners/harness_aware_plugin_evals/harness_aware_plugin_evals.ipynb` (2026-09-23):
  evaluating a plugin or MCP server at three levels of harness fidelity.
- `examples/chatgpt/workspace_agents/workspace-agents-api-trigger.ipynb` (2026-06-18).

**Evals to Promptfoo**
- `examples/evaluation/moving-from-openai-evals-to-promptfoo.md` (2026-06-03): manual
  recreation of evals in Promptfoo. The spec (@84a02f9) says the Evals API shut down 2026-11-30
  and links this guide. Earlier notes here recommended "Datasets", based on web search only.
  The spec does not mention it, so treat it as unverified.

## Relevance to this repo (ChatGPT Team Relay / BIFL)

- **Reference only.** Nothing here is a dependency.
- The AgentCore plugin notebook and the harness-aware plugin evals are the only live entries
  aimed at the relay's primary path (an MCP server packaged as a ChatGPT plugin). Read
  them for tool annotations, auth and eval patterns. Whether "Secure MCP Tunnel" applies to a
  publicly hosted server like `ai.lafiel.me/mcp` is **unverified**.
- The file-search template used for BIFL is now archived. It still documents a valid
  pattern, but it is no longer maintained.
