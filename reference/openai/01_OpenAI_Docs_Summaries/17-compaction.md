---
source_id: oa_docs_compaction
title: Compaction
category: openai_docs
source_urls:
  - https://developers.openai.com/api/docs/guides/compaction
  - https://developers.openai.com/api/docs/guides/conversation-state
  - https://developers.openai.com/api/reference/resources/responses/methods/compact
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — POST /responses/compact and its new ?beta=true twin (operationIds Compactconversation / beta_Compactconversation), CompactResponseMethodPublicBody, CompactResource, ContextManagementParam, CompactionBody, new CompactionTriggerItemParam, the responses-streaming group text — diffed against the July baseline (a327690). Relay behaviour read from app/routes/responses.py. Continuation pattern and ZDR note carried from 2026-08-20 web verification (guide host blocked). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nE '/responses/compact|compaction_trigger|compact_threshold|CompactResponseMethodPublicBody:'
---

# Compaction

> Provenance: operations, schemas, item types and the streaming note are quoted
> from the openai-openapi spec (@21ddab3, fetched 2026-12-08). The continuation
> pattern and ZDR note are **web-verified as of 2026-08-20**, not re-checked —
> the guide host 403s automated fetch.

> **Update 2026-12-21 (spec @84a02f9):** `POST /responses/compact` now also accepts **`reasoning`** and **`tools`** (`CompactResponseMethodPublicBody`). The relay forwards the body unchanged (pass-through since 2026-12-08), so both work through `/v1/responses/compact` with no relay change.

## What it is

Compaction shrinks the context of a **long-running Responses conversation**.
Instead of resending full history, the API produces a **compaction item**
(`type: "compaction"`, `id`, opaque `encrypted_content`, optional `created_by`)
that carries forward prior state and reasoning in fewer tokens.

## Three ways to trigger it

**1. Server-side threshold (automatic).** On `POST /responses`, set
`context_management: [{ "type": "compaction", "compact_threshold": N }]`
(array, ≥1 entry; `compact_threshold` integer **≥ 1000** or null; `compaction`
is the only type). Unchanged since July.

**2. In-band trigger (new since July).** Append an input item
`{ "type": "compaction_trigger" }` — "Compacts the current context. Must be the
final input item." When streaming, `response.compaction.compacting` reports
progress at most every 30 s (no summary content); `response.output_item.done`
carries the final encrypted content. Short compactions may emit no progress event.

**3. Standalone endpoint.** `POST /v1/responses/compact` (operationId
`Compactconversation`) → `CompactResource`.

- Request `CompactResponseMethodPublicBody` (required: `model`): `model`, `input`
  (string ≤ 10,485,760 chars, or an input-item list), `previous_response_id`, `instructions`,
  `prompt_cache_key` (≤ 64 chars), `prompt_cache_retention` (**deprecated**),
  `service_tier`, and new since July `safety_identifier`, `image`
  (`context_compression`), `prompt_cache_options` (`ttl: 30m` only, `mode`).
- Response `CompactResource`: `id`, `object: "response.compaction"`, `output`
  (compacted items), `created_at`, `usage` (`ResponseUsage`, incl. cached and
  cache-write tokens), and new `service_tier`, `safety_identifier`, `image`.
- Spec example now uses `"model": "gpt-6.2-astra"` (was `gpt-5.1-codex-max`,
  which shut down 2026-07-23).

```bash
curl -X POST https://api.openai.com/v1/responses/compact \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{ "model": "gpt-6.2-astra", "input": [ ...prior items... ] }'
```

**Beta twin (new):** `POST /responses/compact?beta=true` (operationId
`beta_Compactconversation`) has the same field set on `Beta*` schemas and accepts
an optional `OpenAI-Beta` header whose only listed value is
`responses_multi_agent=v1` — the same beta flag carried by every `/responses*?beta=true`
path. Correction to the 2026-08-20 note: the GA path's body is
`CompactResponseMethodPublicBody`; `BetaCompactResponseMethodPublicBody` belongs
to the beta twin.

## Continuation pattern

After compaction, append new output items to the prior input, then **drop
everything before the latest compaction item** — it carries the needed context.
Combine with `previous_response_id` / `conversation` for server-side state.
*(Web-verified 2026-08-20.)*

## ZDR

The `/responses/compact` description still links "Compaction (advanced)" in the
conversation-state guide for ZDR-compatible compaction (state not persisted).

## Relation to other features

Complementary to **prompt caching** (`16-prompt-caching.md`): compaction reduces
*how many* tokens you send; caching reduces the *cost/latency* of those sent.
They interact — `context_compacted` is a named prompt-cache miss reason.

## Relevance to this repo

`app/routes/responses.py` serves `POST /v1/responses/compact` as a **pass-through**
to upstream `/responses/compact` (fixed 2026-12-08; before that it was a local
adapter that called plain `/v1/responses` and relabelled the reply, so nothing was
compacted and `previous_response_id`, `prompt_cache_*`, `service_tier` and
`safety_identifier` were dropped). The body is forwarded unchanged; the relay only
fills `model` with `DEFAULT_MODEL` when omitted, since upstream requires it.
Sampling params (`temperature`, `tools`, …) are not part of the compact body and
upstream rejects them. Covered by `tests/test_endpoint_refresh.py`.
Server-side compaction via `context_management` or `compaction_trigger` on
`POST /v1/responses` does pass through, since that route forwards the JSON body
as-is.
