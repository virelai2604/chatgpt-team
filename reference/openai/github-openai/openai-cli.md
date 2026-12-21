---
source_id: gh_openai_cli
title: openai/openai-cli — official CLI for the OpenAI REST API
category: github_reference
source_urls:
  - https://github.com/openai/openai-cli
retrieved_at: 2026-12-21
pinned_commit: 2da68f91fdf2c82696ddd12b66fe58b7dab4210e
fetch_method: blobless clone (--depth 50, deepened to reach the old pin); README, CHANGELOG.md, docs/cli-reference.md, go.mod read locally; tags via git ls-remote
pull_status: fetched
verify: release-please manages versions. Check the latest tag rather than the README. Relay compatibility has not been tried
---

# openai/openai-cli

> Provenance: `fetched` 2026-12-21 at `2da68f9` (last commit 2026-12-20). Reference only, not vendored.
> **933 commits** since the previous pin `3023717` (2026-08-14, v1.8.0).

Official command-line client for the OpenAI REST API (not the Codex coding agent, which
the README points to separately). Written in **Go 1.26** on top of `openai-go/v4`.
**Very active.** Current release: **v1.66.1 (2026-12-20)**, up from v1.8.0 at the last pin.

Install: `brew install openai/tools/openai`, a verified release binary, or
`go install github.com/openai/openai-cli/cmd/openai@latest`. Upgrades are manual by default.

## Facts that matter for probing the relay

From `docs/cli-reference.md`:

- `--base-url` / `OPENAI_BASE_URL` (default `https://api.openai.com/v1`). HTTPS is required
  except for loopback, so `https://ai.lafiel.me/v1` and `http://127.0.0.1:8000/v1` are both allowed.
- `--api-key` / `OPENAI_API_KEY` is sent as `Authorization: Bearer <key>` (openai-go default).
- `--header` / `-H 'Name: Value'` (repeatable) and `OPENAI_CUSTOM_HEADERS` add literal headers.
- `--debug` logs redacted headers and timing. `--format json|yaml|raw` and `--transform`
  (GJSON) shape the output.

## Relevance to this relay

A **manual smoke-test tool**, nothing more. Because the relay accepts `Authorization: Bearer`
as a fallback to `X-Relay-Key` (`app/middleware/relay_auth.py`), the likely-working setup is
the relay key in `OPENAI_API_KEY` with `OPENAI_BASE_URL` set to the relay. `-H 'X-Relay-Key: …'`
is the alternative. Neither has been tried, so treat both as **unverified**.

Caveat: the CLI now covers admin, usage and cost reports, and those endpoints are not
forwarded by the relay. Expect 404s from the relay outside its `/v1/*` surface.
