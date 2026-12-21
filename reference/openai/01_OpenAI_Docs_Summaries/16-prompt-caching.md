---
source_id: oa_docs_prompt_caching
title: Prompt Caching
category: openai_docs
source_urls:
  - https://developers.openai.com/api/docs/guides/prompt-caching
  - https://platform.openai.com/docs/guides/prompt-caching
  - https://openai.com/index/api-prompt-caching/
  - https://openai.com/index/better-prompt-caching-for-gpt-6/
  - https://developers.openai.com/api/docs/pricing
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — prompt_cache_key, prompt_cache_retention (now deprecated), new prompt_cache_options / prompt_cache_breakpoint / PromptCacheDiagnostics / CacheWriteTokensDetails schemas, usage fields, cost token_type enum — and diffed against the July baseline (a327690). Read-discount, write-price multipliers and the GPT-6 caching launch web-searched (developers.openai.com is blocked; pricing-page figures came only via search snippets). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nE 'prompt_cache_(key|retention|options|breakpoint)|cache_write_tokens|PromptCacheTTLEnum'
---

# Prompt Caching

> Provenance: All parameter names, enums, limits and usage fields are quoted from
> the openai-openapi spec (@21ddab3, fetched 2026-12-08). Read discount and
> cache-**write** prices are **web-search only** (pricing page not fetchable;
> figures seen in search snippets and secondary coverage) — reconcile against
> the live pricing page before quoting.

> **Update 2026-12-21:** re-diffed against spec @84a02f9. Prompt-caching schemas have **no semantic change**; enum values (`mode`, `type`) were only re-expressed as documented constants.

## What it is

Prompt caching reuses computation for a **prompt prefix** seen recently, so
repeated leading context (system prompt, tool definitions, long static
documents) is billed cheaper and returns faster. It still works automatically —
by default OpenAI places one **implicit** cache breakpoint — on Chat Completions,
Responses and `/responses/compact`. Since July it is also **controllable**
(explicit breakpoints, TTL, prewarm, diagnostics) on `gpt-5.6` and later.
The July "≥ 1024 tokens" minimum is not stated in the spec; unverified for GPT-6.

## What you pay / save (changed)

- Cache **reads** (`cached_tokens`) bill at a discount — reported **up to ~90%**
  on GPT-5.6/GPT-6 (web search; verify per model).
- Cache **writes are now billed separately** on newer models. The spec's cost
  `token_type` enum is `input`, `output`, `input_cached`,
  `input_cache_write_30m`, `input_cache_write_12h`, `total`, and "`input`
  excludes separately billed cache reads and writes". Web search (unverified):
  30m writes ≈ **1.25×** and 12h writes ≈ **2.5×** the uncached input rate; Azure
  docs say writes are billed only on gpt-5.6+. The July claim "creating a cache
  entry carries no extra fee" is **no longer true** for these models.
- Usage fields:
  - Responses: `usage.input_tokens_details.cached_tokens` and (new, required)
    `cache_write_tokens`, with `cache_write_tokens_details.{ttl_30m_tokens, ttl_12h_tokens}`.
  - Chat Completions: `usage.prompt_tokens_details.cached_tokens` and new
    `cache_write_tokens`.
  - Usage/cost API: `input_cached_tokens`, `input_uncached_tokens`, new
    `input_cache_write_tokens`, `input_cache_write_30m_tokens`,
    `input_cache_write_12h_tokens`, `input_cached_{text,image,audio}_tokens`.

## Request controls

**`prompt_cache_key`** — optional string: "Used by OpenAI to cache responses for
similar requests to optimize your cache hit rates. Replaces the `user` field."
On `/responses/compact` it is capped at **64 chars**. Route requests sharing a
large prefix to the same key; July web guidance of **~15 requests/minute per
key** not re-verified.

**`prompt_cache_options`** (new; "Supported for `gpt-5.6` and later models"):

| Field | Values | Meaning |
|---|---|---|
| `ttl` | Responses: `30m` (default) \| `12h`. Chat Completions & compact: `30m` only | **Minimum** lifetime for every breakpoint written; backend may keep longer. |
| `mode` | `implicit` (default) \| `explicit` | `implicit`: one automatic breakpoint + up to 3 latest explicit ones. `explicit`: no automatic breakpoint, up to 4 explicit; **no explicit breakpoints → no caching**. |
| `prewarm` | bool (Responses only) | Fill the cache without generating output (forces `generate: false`). |
| `comparison_response_id` | `resp_...` (Responses only) | Request cache diagnostics against an earlier response. |

Limits: up to **4 breakpoints written per request**; matching considers up to the
latest **80 breakpoints** in the conversation, no content-block lookback limit.

**`prompt_cache_breakpoint`** (new) — `{ "mode": "explicit", "ttl": "30m"|"12h" }`
on a content block (Responses `input_text` / `input_image` / `input_file`; Chat
text/image/audio/file parts). Marks the exact end of a reusable prefix (not
rounded to a token block); omitted `ttl` inherits the request TTL.

**`prompt_cache_retention`** — now **`deprecated: true`**: "Use
`prompt_cache_options.ttl` instead." Values `in_memory` | `24h`. It expresses a
**maximum** retention, `ttl` a **minimum**; the two are independent. For
`gpt-5.5`, `gpt-5.5-pro` and later only `24h` is supported; older models default
to `24h` unless the org has ZDR (then `in_memory`).

## Diagnostics (new)

The Response object echoes `prompt_cache_options` and, when requested,
`prompt_cache_diagnostics`: `cache_hit` | `cache_miss` | `comparison_response_not_found`
| `unavailable`. A miss carries `reason` — `model_changed`,
`prompt_cache_key_changed`, `tools_changed`, `text_format_changed`,
`reasoning_effort_changed`, `verbosity_changed`, `context_compacted`,
`input_changed`, `service_tier_changed` — plus `cache_missed_tokens`. Admins can
also alert on prompt-cache hit rate (`/organization/health/alert_rules`).
Web search: GPT-6 launch (~2026-09-22) said changing reasoning effort between
responses no longer breaks the cache on GPT-6 — note the miss reason enum still
lists `reasoning_effort_changed`; verify per model.

## How to structure prompts for cache hits

- Static content first (instructions, tool schemas, reference text), variable
  content last — matching is by **prefix**.
- Put an explicit breakpoint at the end of the stable prefix if the implicit one
  lands badly; keep `tools`, `text.format`, `service_tier`, model and effort
  stable across turns (each is a named miss reason).
- Image replay: `image.context_compression` differences between HTTP and
  WebSocket can reduce reuse — pass back the earlier response's value.

## Relation to other features

Composable with server-side conversation state (`previous_response_id` /
`conversation`) and **compaction** (`17-compaction.md`) — but compaction is itself
a cache-miss reason (`context_compacted`). The relay forwards request bodies
unchanged, so these fields pass through; note the relay's own
`/v1/responses/compact` builds a fresh body and drops them (see 17).
