---
source_id: gh_openai_evals
title: openai/evals — evaluation framework for LLM systems (dormant)
category: github_reference
source_urls:
  - https://github.com/openai/evals
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), files read directly
pull_status: fetched
source_url: https://github.com/openai/evals
pinned_commit: 8eac7a7de5215c907fbddc30efdaf316913eccdd
priority: P2
verify: the README still redirects to the hosted Evals product, which shut down 2026-11-30. The redirect is stale; do not follow it.
---

# openai/evals

> Provenance: `fetched` 2026-12-21 at `8eac7a7`. Reference only — not vendored.
> **Dormant: upstream's last commit is 2026-04-14** — unchanged across the
> 2026-08-14, 2026-12-08 and this 2026-12-21 verification. Same SHA three times is
> dormancy, not a verification failure.

## What it is

A Python framework plus a large registry for evaluating LLMs and LLM-backed systems.
Version `3.0.1.post1` in `pyproject.toml`; `requires-python = ">=3.9"`. Latest tags
`3.0.0` / `3.0.1`.

```
evals/           framework: api.py, eval.py, registry.py, metrics.py,
                 cli/, solvers/, completion_fns/, elsuite/, prompt/
evals/registry/  463 eval YAMLs under registry/evals/, plus eval_sets/,
                 modelgraded/, solvers/, completion_fns/, and registry/data/
docs/            build-eval.md, custom-eval.md, eval-templates.md,
                 run-evals.md, completion-fns.md, completion-fn-protocol.md
examples/        end-to-end notebooks
```

Two practical notes for anyone who tries to use it:

- The registry's **datasets are Git-LFS pointers**. A plain clone — including the
  blobless shallow clone used for this snapshot — gives you pointer files, not data.
  You need `git lfs fetch --all && git lfs pull`, or `--include=` for one eval.
- The dependency list is heavy and has drifted into oddity: `anthropic`,
  `google-generativeai`, `langchain`, `datasets`, `docker`, `gymnasium`, `chess`,
  `nltk`, `matplotlib`, `mypy`. Installing this is not a small act.

A model-graded or basic eval needs no Python at all — data in JSON, parameters in YAML
(`docs/eval-templates.md`). Custom-code evals are explicitly not accepted as
contributions.

## Correction to the previous (2026-08-15) snapshot

That snapshot said the README "now points to the hosted Evals product first — check
whether the dashboard covers the need before adopting the framework." The README does
still say that, verbatim:

> You can now configure and run Evals directly in the OpenAI Dashboard.

**That advice is now wrong, and the README is the reason it is wrong.** The hosted
OpenAI Evals API and dashboard **shut down 2026-11-30** (see `OPENAI_REFERENCES.md`
and `cookbook/openai-cookbook-selected.md`). A repo that stopped moving in April 2026
never caught up, so it still advertises a product that no longer exists and links to a
`platform.openai.com` guide path that has moved. The named migration target is
Promptfoo — `examples/evaluation/moving-from-openai-evals-to-promptfoo.md` in the
cookbook, which is one of the few eval entries still live there.

## Relevance to this relay

Unchanged and still a pointer, not a dependency. The relay's gates are structural
(ruff, unit and integration tests asserting routes answer and errors propagate); nothing
measures output quality, because a transparent proxy has no opinion about model output.
The candidate that would change that is still `/v1/responses/compact`, where compaction
can degrade a conversation without any status code saying so.

If that day comes, the live options are this dormant framework (self-hosted, heavy, LFS)
or Promptfoo. Neither is the hosted dashboard any more.
