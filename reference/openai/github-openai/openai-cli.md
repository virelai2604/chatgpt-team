---
source_id: gh_openai_cli
title: openai/openai-cli — official CLI for the OpenAI REST API
category: github_reference
source_urls:
  - https://github.com/openai/openai-cli
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), README + docs/cli-reference.md + docs/auth-status.md + go.mod + CHANGELOG read directly
pull_status: fetched
source_url: https://github.com/openai/openai-cli
pinned_commit: 2da68f91fdf2c82696ddd12b66fe58b7dab4210e
priority: P2
verify: release-please manages versions; read CHANGELOG.md or `openai --version` rather than the README badge
---

# openai/openai-cli

> Provenance: `fetched` 2026-12-21 at `2da68f9`. Reference only — not vendored.
> Upstream's last commit is **2026-12-20** — actively maintained, several releases a week.
> Latest release **v1.66.1 (2026-12-20)**; the pin is one commit past that tag.

Official command-line client for the OpenAI REST API, in **Go** (`go.mod`, now
**`go 1.26.0`**). Not the coding agent — the README sends you to Codex CLI for that.

```
cmd/openai/       the binary
internal/         ~40 packages: commands/, request/, output/, profiles/,
                  audiolive/, imagegallery/, tokenizer/, …
api_reference/    openapi.transformed.yml — its own copy of the OpenAPI document
docs/             ~50 pages incl. cli-reference.md, auth-status.md, doctor.md,
                  debugging.md, profiles.md, api-retirements.md, admin-reference.md
skills/openai-cli/   an Agent Skill shipped with the CLI
generated/  tests/  scripts/  release-please-config.json  AGENTS.md
```

Install: `brew install openai/tools/openai`, a verified prebuilt binary from release
assets, or `go install github.com/openai/openai-cli/cmd/openai@latest` (Go 1.26+).
**Upgrades are manual by default**; `openai updates enable` only works on supported
private installations.

## Pointing it at the relay — the 2026-08 caveat is now answered

The previous snapshot flagged that the relay authenticates with `X-Relay-Key` (falling
back to `Authorization: Bearer`, see `app/middleware/relay_auth.py` lines 49–56) and said
the CLI's auth handling "has to line up… this has not been tried." Read from
`docs/cli-reference.md` and `docs/auth-status.md` at this commit, it lines up two ways:

- **`--base-url`, or `OPENAI_BASE_URL`** (default `https://api.openai.com/v1`) selects the
  backend. HTTPS is required except for `localhost` / literal loopback, so
  `https://ai.lafiel.me/v1` is fine. A nonempty `--base-url` overrides the env var; an
  explicitly empty env value stays empty rather than falling back.
- **`--api-key` / `OPENAI_API_KEY`** sends the credential as an `Authorization` header —
  which is exactly the relay's Bearer fallback path. This is the simple route.
- **`--header` / `-H 'Name: Value'`** sends a literal header, so the relay's preferred
  `X-Relay-Key` works directly: `-H 'X-Relay-Key: …'`. Repeatable; last value wins per
  name, case-insensitively, overriding endpoint defaults. `OPENAI_CUSTOM_HEADERS` does
  the same from the environment, and an API key set by flag or env **overrides** an
  `Authorization` header coming from `OPENAI_CUSTOM_HEADERS`.
- Supplied header values are redacted in `--debug` output and hidden in help.

So: `openai --base-url https://ai.lafiel.me/v1 --api-key "$RELAY_KEY" models list` is the
cheap smoke test the previous snapshot wanted, and `-H 'X-Relay-Key: …'` exercises the
relay's preferred header. Still **not executed against the live relay** from here — the
mechanism is verified from the CLI's own documentation, the round trip is not.

Useful adjuncts when probing: `--debug` (redacted headers + per-attempt timing),
`--debug-body`, `--debug-sse`, `openai doctor` (reports `sources` for `profile`,
`base_url`, `api_credential`, `organization`, `project`), and `--format json`
with `--transform` (GJSON) for scripted assertions.

## Note: a third copy of the OpenAPI document

`api_reference/openapi.transformed.yml` here has **249 paths** against the 272 in
`openai/openai-openapi` and 267 in `openai/openai-python`, while all three declare
`info.version: 2.3.0`. It is the most stale of the three and should not be used as the
input to `scripts/audit_upstream_paths.py`. See `openai-openapi.md` for the full
comparison.
