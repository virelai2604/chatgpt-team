---
source_id: gh_openai_evals
title: openai/evals — evaluation framework for LLM systems
category: github_reference
source_urls:
  - https://github.com/openai/evals
  - https://pypi.org/pypi/evals/json
retrieved_at: 2026-12-21
pinned_commit: 8eac7a7de5215c907fbddc30efdaf316913eccdd
fetch_method: blobless clone (--depth 50 --filter=blob:none), README + pyproject read locally; PyPI JSON; Evals API shutdown text from openai/openai-openapi @84a02f9
pull_status: fetched
verify: GitHub archive flag not checked (GitHub REST API not reachable from this session); confirm on the repo page before citing it as archived
---

# openai/evals

> Provenance: `fetched` 2026-12-21 at `8eac7a7` (last commit 2026-04-14). Same commit as
> the 2026-08-15 pull: **zero new commits** in eight months. Reference only, not vendored.

Open-source framework and registry for evaluating LLMs and LLM-backed systems (Python,
`pyproject.toml`, registry data in Git LFS). Not the same thing as the hosted Evals API
(`/v1/evals`), although the README still sends readers to the dashboard first.

## Status: dormant

- Last commit 2026-04-14 (CI and pre-commit pinning only). The last substantive change was
  2025-11-03, when a suite with defunct dependencies was removed.
- PyPI `evals` is still **3.0.1.post1 (2024-05-01)**. The repo's `pyproject.toml` matches.
- Whether GitHub marks the repo archived is **unverified**.

## The hosted Evals API is gone

The spec (`openai-openapi` @84a02f9) marks every `/evals*` path `deprecated: true` and says
the Evals API **shut down on 2026-11-30**, with a pointer to the cookbook guide "Moving from
OpenAI Evals to Promptfoo" (`examples/evaluation/moving-from-openai-evals-to-promptfoo.md`,
live in `registry.yaml`). Two consequences:

- The README's "configure and run Evals in the OpenAI Dashboard" banner is now stale.
- Do not build on `client.evals.*`. Promptfoo is the migration target the spec names. The
  earlier "Datasets" recommendation in `cookbook/openai-cookbook-selected.md` came from web
  search only, and the spec does not mention it.

The self-hosted framework in this repo does not depend on `/v1/evals` and still runs
against any Chat Completions-compatible endpoint, but it is unmaintained.

## Relevance to this relay

**None today.** The relay's gates are structural (ruff, unit tests, integration tests that
assert routes answer and errors propagate). A transparent proxy has no opinion about model
output, so there is nothing for an output-quality eval to measure.

If the relay ever gains behaviour of its own (for example, if `/v1/responses/compact` ever
did more than pass through), use Promptfoo, not this repo, which is dormant, or the hosted
Evals API, which has shut down.
