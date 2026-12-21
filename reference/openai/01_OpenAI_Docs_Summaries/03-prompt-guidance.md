---
source_id: oa_docs_prompt_guidance
title: Prompt Guidance
category: openai_docs
source_urls:
  - https://developers.openai.com/api/docs/guides/prompt-guidance
  - https://developers.openai.com/api/docs/guides/latest-model
  - https://openai.com/index/practical-guide-building-gpt-6/
  - https://developers.openai.com/api/docs/guides/upgrading-to-gpt-5p5
  - https://developers.openai.com/api/docs/guides/prompting/migrate-from-prompt-object
  - https://platform.openai.com/docs/guides/prompt-engineering
  - https://developers.openai.com/api/docs/guides/reasoning-best-practices
  - https://github.com/openai/openai-cookbook
  - https://raw.githubusercontent.com/openai/openai-cookbook/main/examples/gpt4-1_prompting_guide.ipynb
fetched: 2026-12-21
fetch_method: openai-cookbook blobless clone @dad23fd (2026-12-07) — registry.yaml read for prompting-guide entries and archived flags; GPT-4.1 guide content carried from the July fetch (notebook unchanged in path, now archived). openai-openapi @21ddab3 grepped for reasoning-effort enum, saved-prompt deprecation and model shutdown dates. GPT-5.5 / GPT-6 prompt guidance is WebSearch-only (developers.openai.com and openai.com refuse automated fetch from this environment, 2026-12-08). · 2026-12-21 — WebSearch for GPT-6.3 Astra (2026-12-11) and spec @84a02f9 model descriptions
pull_status: web_verified
verify: Open https://developers.openai.com/api/docs/guides/prompt-guidance (model switcher) in a browser; cookbook check — git show HEAD:registry.yaml | grep -B2 -A12 "Prompting Guide"
---

# Prompt Guidance

> Provenance (2026-12-08): The authoritative prompting guidance has moved off the cookbook into the model-switchable **Prompt guidance** page on developers.openai.com — web-verified only (search excerpts, not full text). Cookbook facts (archived flags) and API facts (effort enum, shutdowns, saved-prompt deprecation) are fetched. The GPT-4.1 / o-series techniques below are retained as **historical**; downgraded `pull_status` from `fetched` to `web_verified` because the current-model content is search-derived.

> **Update 2026-12-21:** **`gpt-6.3-astra`** (released 2026-12-11, web-verified) is now the model the spec names in its `model` descriptions, replacing `gpt-6.2-astra`. No new prompting guide was found in the cookbook. Saved prompts are now fully removed: `prompt` on `POST /responses` returns HTTP 400 `saved_prompts_deprecated` (spec @84a02f9).

## What it is
OpenAI's prompt guidance now lives in three places:
- **Prompt guidance** (`developers.openai.com/api/docs/guides/prompt-guidance`, with `?model=gpt-5.5|gpt-5.6|gpt-6…` variants and per-model pages such as `prompt-guidance-gpt-5p6`) — current, per-model.
- **Latest model / upgrade guides** (`guides/latest-model?model=…`, `upgrading-to-gpt-5p5`, `upgrading-to-gpt-5p6-sol`) and the openai.com **"A model guide for the GPT‑6 family"**.
- **Cookbook** — every model-specific prompting guide is now flagged `archived: true` in `registry.yaml` @dad23fd: GPT-4.1 (2025-04-14), o3/o4-mini (2025-05-26), Prompt Migration (2025-06-26), GPT-5 (2025-08-07), GPT-5.1 (2025-11-13), GPT-5.2 (2025-12-11). No GPT-5.5/5.6/6 prompting notebook exists in the cookbook. Still live: Codex Prompting Guide (2026-02-25) and ChatGPT Enterprise Prompting Guide (2026-04-27).

The old "GPT models vs o-series reasoning models" split is largely obsolete: o1, o3-mini, o4-mini shut down 2026-10-23 and o3 / o3-pro / gpt-5 base family shut down 2026-12-11 (spec deprecation notes). Current models are reasoning-capable GPT-5.5+/GPT-6 with a tunable `reasoning.effort`.

## Current guidance — GPT-5.5 → GPT-6 era (web-verified, verify wording)
From search excerpts of the GPT-5.5 prompt guidance (published ~2026-04-24) and upgrade guide:
- **Don't port old prompts as-is.** Treat a new model as a fresh baseline; start with the smallest prompt that works and add only what evals show is needed.
- **Outcome-first, shorter prompts** beat process-heavy prompt stacks; state the goal, success/stop conditions and constraints.
- Suggested structure opens with **role + context**, then sections such as personality and goal (third-party summaries; exact headings unverified).
- Research workflows: add citation rules, retrieval budgets, missing-evidence behaviour and validation guidance.

From search excerpts of the GPT-6 model guide / prompt guidance:
- Lineup: **GPT-6 Astra** (most demanding work), **GPT-6.1 Sol** (complex work, lower cost), **GPT-6.1 Terra** (visual reasoning, writing), **GPT-6 Luna** (focused, high-volume). All appear in the spec's `ModelIdsResponses` enum (spec example model is `gpt-6.2-astra`).
- Astra follows general instructions more reliably, stays coherent over long tasks, and is **more likely to ask clarifying questions** instead of assuming — design agent loops to handle that.
- Astra defaults to **lists/tables/Markdown**; if you need plain prose, say so explicitly.
- Coding: describe project conventions in the prompt.
- Guidance is framed as starting points written against Astra — evaluate per model.

## Reasoning effort (spec-fetched + web)
- Spec @21ddab3: `reasoning.effort` ∈ `none | minimal | low | medium | high | xhigh | max` (**`max` new since July**); "Not all reasoning models support every value." The July per-model defaults (e.g. gpt-5.1 defaults to `none`) were removed from the spec text.
- Web-verified: GPT-6 Astra supports `low…max`; **Astra and GPT-6.1 Sol do not support `none`**, GPT-6.1 Terra / GPT-6 Sol / Luna do (sources partly inconsistent — check the model page).

## Historical techniques (GPT-4.1 cookbook, archived; o-series)
Still broadly useful, but written for models that are shut down or archived:
- **Agentic reminders** (persistence, "use your tools… do NOT guess", optional planning) raised GPT-4.1 SWE-bench Verified ~20%.
- **Declare tools in the API `tools` field**, not pasted into the prompt (~2% better); detailed behaviour in `description`, examples in the system prompt.
- **Literal instruction-following**; later instructions win on conflict; reserve ALL-CAPS for real emphasis.
- Skeleton: Role/Objective → Instructions → Reasoning steps → Output format → Examples → Context → Final instructions.
- Delimiters: Markdown first, XML for document collections; JSON tested poorly for large doc sets.
- Long context: repeat key instructions at start and end.
- o-series (reasoning best practices): keep prompts simple, avoid explicit "think step by step", use a **developer message**, "Formatting re-enabled" on the first line to get Markdown back. Whether these rules still apply to GPT-5.5+/GPT-6 is **unverified** — the GPT-6 note that Astra defaults to Markdown suggests the markdown-suppression rule is model-specific.

## Relevance to this repo (relay prompt patterns, agents)
- **Saved prompts are gone:** the Responses `prompt` param (prompt-object templates) is deprecated and "OpenAI scheduled the shutdown of saved prompts for November 30, 2026" (spec). Keep any prompts the relay or agents use in application code (`app/`, `examples/agents/`), versioned in git.
- Don't route by "GPT vs o-series" any more; route by `reasoning.effort` and validate the value per model (Astra/6.1 Sol reject `none`).
- Keep declaring tools via `tools` (the relay's `app/api/tools_api.py` manifest), not prompt text.
- If a downstream consumer needs plain text, add an explicit "no Markdown, prose only" instruction for GPT-6-family targets.
- When bumping `DEFAULT_MODEL` (currently `gpt-5.5`), re-baseline prompts rather than reusing them — that is OpenAI's stated guidance from GPT-5.5 on.

## Verify / TODO
- Read the full Prompt guidance page per model in a browser (developers.openai.com blocked here); confirm structure headings and GPT-6 specifics.
- Confirm developer-message and "Formatting re-enabled" behaviour on GPT-5.5+/GPT-6.
- Confirm per-model `reasoning.effort` support and defaults (sources disagree on `none`).
- Re-check cookbook `registry.yaml` for any new non-archived prompting guide.
