---
source_id: gh_openai_codex
title: openai/codex — Codex CLI coding agent
category: github_reference
source_urls:
  - https://github.com/openai/codex
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), README + docs/ listing + layout read directly; release version from git ls-remote --tags (GitHub releases API is not reachable from this session)
pull_status: fetched
source_url: https://github.com/openai/codex
pinned_commit: 37c4a209808a03963c1d4384cd1c64c4d2bac26f
priority: P2
verify: moves many times a day; in-repo version strings are placeholders (0.0.0 / 0.0.0-dev) — read the rust-v* tags or the releases page, never Cargo.toml or package.json
---

# openai/codex

> Provenance: `fetched` 2026-12-21 at `37c4a20`. Reference only — not vendored.
> Upstream's last commit is **2026-12-21** — the fastest-moving repo in this catalog.
> Latest release tag `rust-v0.179.0` (pre-release line reaches `0.106.0-alpha.*` under a
> separate tag scheme). `CHANGELOG.md` is a stub that points at the releases page.

Codex CLI: a coding agent from OpenAI that runs **locally on your computer**.
Predominantly Rust, with a thin npm wrapper (`@openai/codex`) and standalone installers.
Apache-2.0.

```
codex-rs/        142 crates — core/, cli/, exec/, app-server*/, codex-mcp/,
                 code-mode*/, sandbox-related, cloud-client/, chatgpt/, config/, …
codex-cli/       npm wrapper (bin/codex.js)
sdk/             python/, typescript/, python-runtime/ — the Codex SDK
docs/            getting-started, config, authentication, sandbox, exec,
                 execpolicy, skills, slash_commands, agents_md
BUILD.bazel  MODULE.bazel  flake.nix  justfile  tools/  patches/  third_party/
```

Install (per the current README): `curl -fsSL https://chatgpt.com/codex/install.sh | sh`,
the PowerShell equivalent on Windows, or `npm install -g @openai/codex`. Standalone
installers fetch from `releases.openai.com/codex` and fall back to GitHub Releases
(`CODEX_INSTALLER_USE_RELEASES_OPENAI_COM=false` forces the fallback). There is also
`codex app` for a desktop experience, IDE extensions, and Codex Web at
`chatgpt.com/codex` — three different products sharing the name.

**Version strings in the tree are placeholders.** `codex-cli/package.json` says
`0.0.0-dev` and the Rust crates say `0.0.0`; the real version is stamped at build time.
Do not quote either as the released version.

## What it is not

Still **not an API surface**, and nothing in it belongs in the relay. Worth restating
because the name collides with the ChatGPT "Codex" product, with Codex Web, and with
`openai/codex-action` — and because it remains by far the largest repo in this catalog.

## What changed since the 2026-08-15 snapshot

That snapshot described the repo as "~46 MB of `.rs` plus a `package.json` wrapper." The
shape has grown in two ways that matter to anyone reading this file for direction:

- **`sdk/` now exists** — Python and TypeScript SDKs for driving Codex programmatically,
  with their own examples, notebooks and release tooling. Previously the only programmatic
  hook was `codex exec`.
- **`codex-rs/codex-mcp` and the `app-server*` crates** are first-class. Codex speaks MCP
  and runs a local app server; `docs/skills.md` and `docs/slash_commands.md` document the
  extension surfaces.

The build is Bazel-based (`MODULE.bazel`, `BUILD.bazel`, `rbe.bzl`) with a Nix flake.

## Relevance to this relay

Indirect, as before: a tool that might be used *on* this repo, not by it. The concrete
hook is still `codex exec`, which `openai/codex-action` wraps for CI — see
`codex-action.md`. The new `sdk/` directory is the thing to look at if that hook ever
needs to be driven from Python rather than a shell step; it has not been evaluated here.
