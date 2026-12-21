---
category: mixed
priority: P1-P2
fetched: 2026-07-07
fetch_method: developers.openai.com 403s automated fetch; these are SUMMARIES pending a manual browser pull. GitHub repos summarized from known structure.
pull_status: summary_only
verify: open each source_url in a browser and split into full snapshots when needed.
---

# Pending reference summaries (verify against source)

> ⚠️ Not full snapshots. Grouped here to record the remaining top-20 items with
> honest `summary_only` status. Promote any to its own `fetched` file when pulled
> in a browser.

## #3 — Workspace Agent access token / auth
`https://developers.openai.com/workspace-agents/authentication`
- A **Workspace Agent access token** is scoped ONLY to Workspace Agent API
  operations (triggering runs). Keep it **separate from `OPENAI_API_KEY`**.
- Use a **service account** for agent-owned accounts; least privilege.

> #5 (MCP Apps in ChatGPT) and #6 (Skills/Tools) now have dedicated snapshots:
> `apps-sdk/mcp-apps-in-chatgpt.md` and `tools-skills/openai-tools-skills.md`.

## #9 — Codex / ChatGPT Sites
`https://developers.openai.com/codex`
> Promoted 2026-08-15 to `github-openai/openai-sites.md` (`fetched`, pinned at
> `9d3c7dd`), which carries the constraint in full: Sites are for public/demo/status
> pages only, and `ai.lafiel.me` must stay a live backend, never a static Site.

## Repos (P1–P2) — reference, do not vendor

Most of this list has been promoted to its own `fetched` file. Nothing is
outstanding — the last remaining item, `openai/openai-openapi`, was resolved on
2026-12-21:

> **RESOLVED 2026-12-21 — promoted to `github-openai/openai-openapi.md`**
> (`fetched`, pinned at `84a02f9`), and the open question is answered with
> measurement rather than assumption.
>
> The question was whether a separate pull is worth it, given that
> `api_reference/openapi.transformed.yml` inside `openai/openai-python`
> "already carries the same content". **It does not.** Both documents were
> parsed at their own HEAD on 2026-12-21:
>
> - `openai-openapi/openapi.yaml` @`84a02f9`: **272 paths**, 89 under
>   `/organization`, 34 webhooks, 2675 schemas.
> - `openai-python/api_reference/openapi.transformed.yml` @`f8be693`:
>   **267 paths**, 84 under `/organization`, 33 webhooks, 2665 schemas.
> - Five paths exist only upstream, all organization-admin
>   (`/organization`, `/organization/api_key_expiry_policy`,
>   `/organization/api_key_settings`, `/organization/service_tier_settings`,
>   `/organization/projects/{project_id}/api_key_expiry_policy`); zero exist
>   only in the python copy. The schema sets diverge both ways, and the
>   python-only names are codegen artifacts (`ChatModel`, `FilePurpose`,
>   `CreateRunRequestWithoutStream`) — `.transformed.yml` is a generator
>   input, not a mirror. `openai-cli` carries a third copy at 249 paths, and
>   all three declare `info.version: 2.3.0`, so that field is useless as a
>   freshness signal.
>
> **Does the difference matter to `scripts/audit_upstream_paths.py`?** Not for
> the relay's current routes. Neither document prefixes paths with `/v1`
> (both declare `servers: https://api.openai.com/v1`), so the script's control
> assertion passes against either; deprecated operations are identical (61 in
> each, no one-sided difference), so the drift check — the only non-zero exit —
> cannot change answer; and the relay serves no `/v1/organization*` route. Only
> the coverage report shifts, listing `/organization` at 89 paths instead of 84.
>
> **Conclusion:** keep the openai-python copy as the audit script's input (it is
> what the script documents and what `app/api/action_schemas.py` derives from),
> and pull `openai/openai-openapi` separately when the question is what the API
> currently offers — it is the publication point and runs a few paths ahead of
> the SDK regeneration cycle. Full evidence in
> `github-openai/openai-openapi.md`.

> Promoted on 2026-12-21 from a local shallow clone (`pull_status: fetched`):
> `openai-quickstart-python` → `github-openai/openai-quickstart-python.md`.
> Pinned at `ec8890d`; dormant since 2024-02-29 and built on the sunset
> Assistants API, so it is a record rather than a template.

> Promoted on 2026-08-15, all `pull_status: fetched` from local shallow clones:
> `openai-node` → `node-sdk/openai-node.md` (already fetched 2026-07-16),
> `openai-cookbook` → `cookbook/openai-cookbook-selected.md`,
> `evals` → `github-openai/evals.md`,
> plus `chatgpt-retrieval-plugin`, `tiktoken`, `codex`, `codex-action`,
> `openai-cli`, `sites`, and the two `openai-developers-for-*` bundles under
> `github-openai/`.
