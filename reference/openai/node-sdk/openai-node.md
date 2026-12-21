---
source_id: gh_openai_node
title: openai/openai-node (official JS/TS SDK) — package + runtime metadata
category: node_sdk_metadata
source_urls:
  - https://github.com/openai/openai-node
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), package.json + CHANGELOG.md + layout read directly
pull_status: fetched
source_url: https://github.com/openai/openai-node
pinned_commit: 9fbad3a85d5f6ed5c36a32d5e698636bf4bb9198
priority: P1
verify: version moves several times a week — read package.json or CHANGELOG.md at a commit, not this table, before pinning
---

# openai/openai-node — SDK metadata

> Provenance: `fetched` 2026-12-21 at `9fbad3a`. Reference only — not vendored.
> Upstream's last commit is **2026-12-20** — actively maintained.
> **Metadata only** — package/runtime/version facts, not an API walkthrough. The Node
> **Agents** SDK is a separate repo (`agents-sdk/openai-agents-js.md`).

## Three corrections to the 2026-07-16 snapshot

The previous file is wrong on all three of its headline facts. Stated plainly because it
was the only Node source in this catalog:

| Claim in the old file | Verified at `9fbad3a` |
|---|---|
| Latest version **6.47.0** (2026-07-14) | **7.80.0** (released 2026-12-19) — a major version later |
| **Node.js 20 LTS+** minimum | `engines.node` is **`>=22.0.0`** |
| Sources read from the **`master`** branch | the default branch is **`main`**; `master` no longer serves these files |

The old file also left `baseURL` as "confirm exact option name/casing" — it is
`baseURL`, documented in the current README, and `NODE_VERSION_POLICY.md` now records
the support policy that governs the floor above.

## Package

| Field | Value |
|---|---|
| **Package** | `openai` (npm) |
| **Install** | `npm install openai` |
| **Language** | TypeScript / JavaScript |
| **Version at this commit** | **7.80.0** (2026-12-19); latest tags v7.78.0 → v7.80.0 |
| **Node floor** | **>= 22.0.0** (`engines.node`) |
| **License** | Apache-2.0 |
| **Package manager** | pnpm 11.5.1 (`pnpm-workspace.yaml`); lint/format via oxlint + oxfmt |

```
src/        client.ts, resources/, realtime/, live/, beta/, providers/,
            auth/, helpers/, azure.ts, bedrock.ts, streaming.ts
api.md      generated API index
api_reference/  its own copy of the OpenAPI document
docs/  examples/  tests/  ecosystem-tests/  tasks/  scripts/
MIGRATION.md  NODE_VERSION_POLICY.md  AGENTS.md  release-please-config.json
```

## Client instantiation

```ts
import OpenAI from 'openai';
const client = new OpenAI({
  apiKey: process.env['OPENAI_API_KEY'],
  baseURL: 'https://ai.lafiel.me/v1',   // the relay hook
});
```

`src/auth/` and `src/providers/` carry the alternatives to a static key — cloud
workload-identity auth, plus `azure.ts` and `bedrock.ts` for those gateways.

## Recent changelog (read at this commit)

| Version | Date | Summary |
|---|---|---|
| **7.80.0** | 2026-12-19 | tool changes in Responses configuration updates; request timeouts enforced while reading HTTP error bodies; interrupted SSE reads distinguished from caller stops; lower CPU per server-sent event |
| 7.79.0 | 2026-12-18 | Live speech eagerness, audio delegation, WebRTC video |
| 7.78.0 | 2026-12-18 | audio in Responses tool results; saved agent environments in sessions |

The release cadence is roughly daily-to-weekly and driven by `release-please`.

## Relevance to this repo (ChatGPT Team Relay / BIFL)

- Still the **base OpenAI SDK** a Node relay client would use; `baseURL` is what points it
  at `ai.lafiel.me/v1`, as against the Agents SDK's higher-level orchestration layer.
- **The Node floor moved from 20 to 22.** Any relay-side Node service or CI image still
  targeting Node 20 cannot install current `openai`. That is the one fact in this file
  with a consequence.
- `MIGRATION.md` is the path for anything still on the v6 line.
