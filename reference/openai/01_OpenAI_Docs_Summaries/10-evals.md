---
source_id: oa_docs_evals
title: Evals
category: openai_docs
source_urls:
  - https://github.com/openai/evals
  - https://raw.githubusercontent.com/openai/evals/main/README.md
  - https://platform.openai.com/docs/guides/evals
  - https://github.com/openai/openai-openapi
  - https://developers.openai.com/api/docs/deprecations
  - https://community.openai.com/t/deprecation-notice-evals-will-be-shut-down-on-november-30th-2026/1385537
  - https://github.com/openai/openai-cookbook/blob/main/examples/evaluation/moving-from-openai-evals-to-promptfoo.md
fetched: 2026-12-21
fetch_method: openai-openapi master @21ddab3 parsed with python-yaml and diffed against the 2026-07-14 baseline (all /evals* and /fine_tuning/alpha/graders/* operations, CreateEvalRequest, CreateEvalRunRequest, Grader* schemas); openai/evals README re-fetched raw (HEAD 8eac7a7, unchanged); openai-cookbook @dad23fd blobless clone for registry.yaml + the Promptfoo migration guide; WebSearch for the deprecations-page timeline (developers.openai.com is blocked to automated fetch). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: grep -n "Evals API for November 30, 2026" openapi.yaml  # every /evals* operation now carries deprecated: true
---

# Evals

> Provenance: Endpoint list and deprecation text come from `openai-openapi` @`21ddab3` (fetched 2026-12-08), diffed against July; the read-only date (2026-10-31) and announcement date (2026-06-03) are **web-verified only** (WebSearch summary of the developers.openai.com deprecations page and an OpenAI community notice). The `openai/evals` README was re-fetched and is unchanged since July.

> **Update 2026-12-21 (spec @84a02f9) — correction:** the graders endpoints (`/fine_tuning/alpha/graders/run` and `/validate`) are **now marked deprecated**. They went with self-serve fine-tuning, which shut down **2026-12-15**. The "graders are not deprecated" line below was true on 2026-12-08 and is no longer. For eval gates, use Promptfoo or plain pytest assertions; the open-source `openai/evals` repo is unaffected.

## What it is

Two separate surfaces, easy to conflate:

1. **`openai/evals`** — open-source (MIT) Python framework + Git-LFS registry, run locally with `oaieval`. Code-first; unaffected by the platform shutdown (it is just a repo), but its README still points users to the now-retired Dashboard Evals.
2. **Platform Evals API / Dashboard** — hosted product (`/evals`, runs, output items) with structured graders. **Deprecated; shutdown scheduled 2026-11-30 — that date has passed as of this refresh.** OpenAI's stated replacement is **Promptfoo**.

## Status change since July (most important)

- Spec @21ddab3 marks **every** `/evals*` operation `deprecated: true` with: "Deprecated. OpenAI scheduled the shutdown of the Evals API for November 30, 2026. Migrate to Promptfoo." (link: `developers.openai.com/cookbook/examples/evaluation/moving-from-openai-evals-to-promptfoo`).
- Web-verified timeline: deprecation announced **2026-06-03**; existing evals **read-only from 2026-10-31**; dashboard + API shutdown **2026-11-30**. Secondary sources say eval-workflow graders are included and that saved prompts / Agent Builder share the same date (the spec independently confirms saved prompts: "OpenAI scheduled the shutdown of saved prompts for November 30, 2026").
- The July file's "UNVERIFIED third-party deprecation claim" is now **confirmed** by the spec.
- **Not verified:** whether `/evals` calls now return errors (no API key used here).

## Open-source framework (openai/evals) — from fetched README

README on `main` (HEAD `8eac7a7`) is unchanged since July. Key facts:

- `pip install evals`; **Python 3.9** minimum; needs `OPENAI_API_KEY`. Dev: clone + `pip install -e .`.
- Registry in **Git-LFS** (`git lfs fetch --all && git lfs pull`, or `--include=evals/registry/data/${eval}`).
- Two authoring paths: YAML + JSON model-graded evals (no code) and custom Python evals; Completion Function Protocol for chains / tool-using agents.
- Contribution rule (verbatim): "Please note that we are currently not accepting evals with custom code!"
- Optional Snowflake logging; W&B integration; MIT licence.
- Banner still reads "You can now configure and run Evals directly in the OpenAI Dashboard" — stale given the shutdown.

## Platform Evals API (deprecated) — endpoints from spec

All operations below are `deprecated: true` @21ddab3. **One structural change vs July:** cancel moved off the run path.

| Path | Method → operationId | Change vs July |
|------|----------------------|----------------|
| `/evals` | GET `listEvals` / POST `createEval` | deprecated |
| `/evals/{eval_id}` | GET `getEval` / POST `updateEval` / DELETE `deleteEval` | deprecated |
| `/evals/{eval_id}/runs` | GET `getEvalRuns` / POST `createEvalRun` | deprecated |
| `/evals/{eval_id}/runs/{run_id}` | GET `getEvalRun` / DELETE `deleteEvalRun` | **POST `cancelEvalRun` removed here** |
| `/evals/{eval_id}/runs/{run_id}/cancel` | POST `cancelEvalRun` | **NEW** ("Cancel an ongoing evaluation run.") |
| `/evals/{eval_id}/runs/{run_id}/output_items` | GET `getEvalRunOutputItems` | deprecated |
| `/evals/{eval_id}/runs/{run_id}/output_items/{output_item_id}` | GET `getEvalRunOutputItem` | deprecated |

Request shapes unchanged since July:
- `CreateEvalRequest.data_source_config` ∈ `custom` | `logs` | `stored_completions`.
- `CreateEvalRequest.testing_criteria[]` ∈ `label_model`, `string_check`, `text_similarity`, **`python`**, `score_model` (the `python` grader was already present in July but omitted from the old summary). Graders reference data as `{{item.var}}` and model output as `{{sample.output_text}}`.
- `CreateEvalRunRequest.data_source` ∈ `jsonl` | `completions` | `responses`.

**Graders outside Evals:** `/fine_tuning/alpha/graders/run` (`runGrader`) and `/fine_tuning/alpha/graders/validate` (`validateGrader`) are **not** marked deprecated in the spec. Grader schemas present: `GraderStringCheck`, `GraderTextSimilarity`, `GraderLabelModel`, `GraderScoreModel`, `GraderPython`, `GraderMulti`. Whether the 2026-11-30 shutdown reaches these fine-tuning grader endpoints is **unverified** (one secondary source says graders are included).

## Migration path: Promptfoo (from fetched cookbook guide)

Cookbook "Moving from OpenAI Evals to Promptfoo" (`registry.yaml` date 2026-06-03): "OpenAI is winding down the Evals product and recommends Promptfoo". Mapping: eval → `promptfooconfig.yaml`; graders/testing criteria → Promptfoo assertions/metrics; runs → `promptfoo eval -c promptfooconfig.yaml --no-cache`, view with `promptfoo view`, check config with `promptfoo validate config -c ...`. Migration is **manual** ("does not require an OpenAI Evals export feature"); similarity and LLM-judge graders must be re-validated because scores may differ. Several newer cookbook entries (`registry.yaml` @dad23fd) use Promptfoo for agent evals.

## Relevance to this repo (quality gates for relay/agent outputs)

- Do **not** build relay quality gates on the Platform Evals API — it is past its shutdown date. The relay has no `/v1/evals` route (not in `app/routes/`), so nothing to remove.
- For CI gates on relay/agent output, use Promptfoo (config file in-repo, runs in CI) or plain pytest assertions in `tests/`. Promptfoo `assert` types cover the same deterministic (string/similarity) and LLM-judge cases the old graders did.
- `openai/evals` remains usable offline for benchmark-style regression suites but is heavy (Git-LFS, Python 3.9-era tooling).

## Verify / TODO

- [ ] Confirm current behaviour of `/v1/evals*` (expected: shut down) and whether `/fine_tuning/alpha/graders/*` survived, against the live deprecations page (`developers.openai.com/api/docs/deprecations`, blocked here).
- [ ] The 2026-10-31 read-only date and "graders included" scope are web-search-derived; reconcile in a browser.
- [ ] Watch for `openai/evals` README/archival changes now that the hosted product it advertises is gone.
