# docs/

Governance, status checkpoints, and workspace registries for the
`chatgpt-team` relay.

For the **project overview** (what the relay is, API surfaces, guardrails,
quickstart) see the repository root [`README.md`](../README.md). The relay runs
on **Render** (`render.yaml`, service `chatgpt-team-relay`, health check
`/v1/health`) via `uvicorn app.main:app`; CI is `.github/workflows/ci.yml`
(ruff + pytest + Gitleaks). This folder holds documentation only — no code.

## policies/

Source-hygiene and write-target rules.

- [`WRITE_TARGET_POLICY.md`](policies/WRITE_TARGET_POLICY.md)
- [`database-role-map.md`](policies/database-role-map.md)
- [`openai_workspace_index_exclusion_policy.md`](policies/openai_workspace_index_exclusion_policy.md)
- [`p4_index_pointer.md`](policies/p4_index_pointer.md) — the local retrieval
  index (SQLite/Chroma) stays local; commit pointers and checkpoints only.

## status/

Dated verification checkpoints. Each is a **historical** snapshot with its own
date and explicit "not proven" caveats — never a claim of current runtime health.

- [`archive_intake_audit_20260814.md`](status/archive_intake_audit_20260814.md)
- [`source_manifest_preflight_v5_final_consistency_closure_20260813_221526.md`](status/source_manifest_preflight_v5_final_consistency_closure_20260813_221526.md)
- [`openai_workspace_current_retrieval_eval_state_20260721.md`](status/openai_workspace_current_retrieval_eval_state_20260721.md)
- [`openai_workspace_post_cleanup_project_source_verification_20260721.md`](status/openai_workspace_post_cleanup_project_source_verification_20260721.md)
- [`p4_v2_5_6_reconciliation_20260815.md`](status/p4_v2_5_6_reconciliation_20260815.md) — P4 spec reconciled to active v2.5.6.

## OpenAI docs refresh checkpoint — 2026-12-21

Re-diffed `openai/openai-openapi` @84a02f9 against the 2026-12-08 baseline @21ddab3 (261 → 272 paths, none removed):

- 14 of the 17 summaries in `reference/openai/01_OpenAI_Docs_Summaries/` carry a dated "Update 2026-12-21" block. The three not re-checked (01 projects, 04 skills, 12 apps-sdk) keep their 2026-12-08 date.
- New [`reference/openai/api-surface-delta-20261208-to-20261221.md`](../reference/openai/api-surface-delta-20261208-to-20261221.md). Upstream pins were refreshed in place in `reference/manifests/openai_upstream_pins_20261208.json` (#89), and the 9 repo snapshots under `reference/openai/` were refreshed from clones in the same PR.
- Headline changes: GPT-6.3 Astra (2026-12-11); self-serve fine-tuning shut down 2026-12-15, graders included; Videos/Sora and several image models shut down. Relay impact: none. `scripts/audit_upstream_paths.py` shows 0 deprecation drift.

## OpenAI docs refresh checkpoint — 2026-12-08

The OpenAI reference material was re-verified on this date, and these are the files to trust for it:

- `reference/openai/01_OpenAI_Docs_Summaries/`: all 17 summaries were refreshed against `openai/openai-openapi` @21ddab3, diffed against the July baseline @a327690 (162 → 261 paths, none removed).
- [`openai_workspace_priority_links.md`](openai_workspace_priority_links.md): added model-selection links. The Evals section is now a deprecation and migration section, and the Agents SDK, Agents API and plugins paths are updated.
- [`OPENAI_REFERENCES.md`](../OPENAI_REFERENCES.md): SDK version table, live cookbook notebooks only, and a table of retired surfaces.

What changed in the relay on the same date:

- New `/mcp` endpoint, replacing Custom GPT Actions, which retire 2026-12-11.
- `/v1/responses/compact` now passes through to OpenAI.
- `/v1/embeddings` now returns upstream error statuses instead of 200.

Like `status/`, this is a dated snapshot. Re-verify before relying on any model, date or link.

## workspace/

Project-split registries for the local OpenAI Workspace / OpenClaw projects
(pointer-only; local paths are recorded, not their contents).

- [`PROJECTS_REGISTRY_2026-08-20.md`](workspace/PROJECTS_REGISTRY_2026-08-20.md)
- [`PROJECTS_SPLIT_CHECKPOINT_2026-08-20.md`](workspace/PROJECTS_SPLIT_CHECKPOINT_2026-08-20.md)
- [`openclaw/README.md`](workspace/openclaw/README.md)
- [`openclaw/PROJECTS_SPLIT_CHECKPOINT_2026-08-20.md`](workspace/openclaw/PROJECTS_SPLIT_CHECKPOINT_2026-08-20.md)

## Related

- Curated OpenAI reference material lives under
  [`reference/openai/`](../reference/openai/) (docs summaries, source register,
  upstream pins) and is indexed from [`OPENAI_REFERENCES.md`](../OPENAI_REFERENCES.md).
