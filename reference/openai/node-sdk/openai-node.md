---
source_id: gh_openai_node
title: openai/openai-node (official JS/TS SDK) — README + changelog metadata
category: node_sdk_metadata
source_urls:
  - https://github.com/openai/openai-node
  - https://registry.npmjs.org/openai
retrieved_at: 2026-12-21
pinned_commit: 9fbad3a85d5f6ed5c36a32d5e698636bf4bb9198
fetch_method: blobless clone (--depth 50 --filter=blob:none); README.md, CHANGELOG.md, MIGRATION.md, NODE_VERSION_POLICY.md, package.json read locally; npm registry JSON for dist-tags
pull_status: fetched
verify: version moves almost daily. Check npm (openai) or CHANGELOG for the current release before pinning
---

# openai/openai-node — SDK metadata

> Provenance: `fetched` 2026-12-21 at `9fbad3a` (last commit 2026-12-20). The previous pull
> (2026-07-16) had no pinned commit and recorded **6.47.0**. **Metadata only**: package,
> runtime and version facts, not an API walkthrough. The Node **Agents** SDK is a separate
> repo (`agents-sdk/openai-agents-js.md`).

## Package

| Field | Value |
|---|---|
| **Package** | `openai` (npm) |
| **Install** | `npm install openai` (Deno: import from npm) |
| **Language** | TypeScript / JavaScript, zero runtime deps, built-in Web `fetch` |
| **Latest version** | **7.80.0** (npm `latest`, 2026-12-19). Releases are near-daily, so verify before pinning |
| **Status** | Very active. Ignore the stale npm `next`/`alpha`/`beta` dist-tags (4.x/5.x from 2023–2025) |

## Breaking change since the last pull: v7.0.0 (2026-07-27)

- The **only** listed breaking change is **Node.js 22 minimum** (`engines.node >=22.0.0`).
  Node 20 reached EOL on 2026-04-30 and is no longer supported. The README matrix lists
  Node 22 and 24 LTS.
- `NODE_VERSION_POLICY.md` (new) codifies the policy: support follows Node LTS lifecycle,
  a runtime-floor raise ships only in an SDK major, and retirement is announced at least
  six months ahead.
- Other runtimes are unchanged: Deno 1.28+, Bun 1.0+, Cloudflare Workers, Vercel Edge,
  Nitro 2.6+, Jest 28+ (node env), and browsers only with `dangerouslyAllowBrowser: true`.
- `MIGRATION.md` still describes the older move to built-in fetch with named path params,
  for example `vectorStores.files.retrieve(fileId, { vector_store_id })`. It is not v7-specific.

## Client instantiation

```ts
import OpenAI from 'openai';
const client = new OpenAI({ apiKey: process.env['OPENAI_API_KEY'], baseURL: 'https://ai.lafiel.me/v1' });
```

`baseURL` (this casing) is confirmed in the README, where it is used for Azure and mTLS
endpoints. The API key is sent as `Authorization: Bearer`, which the relay accepts as its
fallback to `X-Relay-Key`.

## Primary API surfaces

`client.responses.create()` (primary) and `client.chat.completions.create()`. Recent
releases (7.7x) focus on Responses config/tool updates, streaming robustness, and spec syncs.

## Relevance to this repo

- **None in-tree**: the relay has no Node code. This is what a Node client of the relay would
  use, pointed at the relay with `baseURL` and given the relay key as `apiKey`.
- Any Node consumer must be on **Node 22+** to use 7.x.
