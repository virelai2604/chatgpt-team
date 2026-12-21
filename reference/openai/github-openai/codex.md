---
source_id: gh_openai_codex
title: openai/codex — Codex CLI coding agent
category: github_reference
source_urls:
  - https://github.com/openai/codex
  - https://registry.npmjs.org/@openai/codex
retrieved_at: 2026-12-21
pinned_commit: 37c4a209808a03963c1d4384cd1c64c4d2bac26f
fetch_method: sparse blobless clone (--depth 50 --filter=blob:none --sparse; docs/ only), README + docs read locally; tags via git ls-remote; npm registry JSON
pull_status: fetched
verify: moves daily. Check the release notes before pinning a version in any workflow
---

# openai/codex

> Provenance: `fetched` 2026-12-21 at `37c4a20` (last commit 2026-12-21). Reference only, not vendored.
> Previous pin `22bf16a` (2026-08-15, PR #38678). The exact commit count was **not determined**
> because the history is too deep for a shallow fetch. PR/issue numbers have advanced to
> #69839, which suggests thousands of commits.

Codex CLI: OpenAI's coding agent that runs **locally**. Rust workspace (`codex-rs/`, Bazel
build) with an npm wrapper. **Extremely active.**

- Latest stable: **0.179.0** (npm `@openai/codex` `latest`, 2026-12-17; tag `rust-v0.179.0`).
  Alpha channel: `0.180.0-alpha.16`.
- Install has changed: the README now leads with standalone installers
  (`curl -fsSL https://chatgpt.com/codex/install.sh | sh`, PowerShell equivalent) that download
  from `releases.openai.com/codex` with a GitHub Releases fallback. `npm i -g @openai/codex`
  and `brew install --cask codex` still work.
- `codex app` launches the desktop app. Sign-in with ChatGPT is the recommended auth, and an API
  key needs extra setup. Most docs now live on developers.openai.com/codex (not fetchable
  here). The in-repo `docs/` is mostly link stubs.
- New footprint: **openai-agents v1 alpha embeds Codex** (`openai-codex-cli-bin==0.173.0`)
  as its agent loop. See `agents-sdk/openai-agents-sdk.md`.

## What it is not

It is **not an API surface**, and nothing in it belongs in the relay. Worth stating plainly
because the name collides with the ChatGPT "Codex" product, with Codex Web, and with
`codex-action`.

## Relevance to this relay

Indirect: a tool used *on* this repo, not *by* it.

- `codex exec`, wrapped by `openai/codex-action` for CI. See `codex-action.md`.
- Codex is an MCP client (`codex-rs/codex-mcp/`). In principle it could connect to the
  relay's `/mcp` with a `RELAY_KEY` bearer token. The config keys and whether Codex
  completes the relay's OAuth flow are **unverified**: the config reference is on
  developers.openai.com, which blocks automated fetch.
