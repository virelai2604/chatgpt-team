---
category: api-surface
priority: P1
fetched: 2026-12-08
fetch_method: machine diff of api_reference/openapi.transformed.yml between two pinned commits of openai/openai-python, read from shallow clones
pull_status: fetched
source_url: https://github.com/openai/openai-python/blob/main/api_reference/openapi.transformed.yml
pins:
  - from: 10ee3f0da2ac6f93345c1204bd7bb1a2faa79ff2  # v3.1.0, 2026-08-14
  - to:   606208213935df7e5c6cea1f23547fc78d42bb9f  # 2026-12-07
---

# OpenAI API surface: 2026-08-15 → 2026-12-08

Diff of the official OpenAPI document between the two pinned commits. This is the
machine-checked companion to `01_OpenAI_Docs_Summaries/`, which is written from the
docs pages: the summaries say what OpenAI *describes*, this says what the spec
*declares*. Reproduce with `scripts/audit_upstream_paths.py`.

## Scale

|                | 2026-08-15 (`10ee3f0d`) | 2026-12-08 (`60620821`) |
|---|---|---|
| paths          | 182 | 258 |
| endpoint groups| 26  | 33  |
| document size  | 2.85 MB | 4.27 MB |

**+76 paths, 0 removed.** Nothing OpenAI served in August stopped being declared.

## Seven new endpoint groups

| Group | Paths |
|---|---|
| `/agents` | 37 |
| `/live` | 7 |
| `/vaults` | 4 |
| `/webhook_endpoints` | 4 |
| `/safety` | 2 |
| `/decisions` | 1 |
| `/webhook_event_types` | 1 |

`/agents` alone is larger than the relay's entire proxied surface (32 paths). None
of these are served here, and none are required to be — the relay's scope is private
ChatGPT Actions, not API parity. Recorded so the gap is a decision rather than an
oversight.

## Newly deprecated (8)

```
/audio/translations
/images/variations
/evals
/evals/{eval_id}
/evals/{eval_id}/runs
/evals/{eval_id}/runs/{run_id}
/evals/{eval_id}/runs/{run_id}/output_items
/evals/{eval_id}/runs/{run_id}/output_items/{output_item_id}
```

Only one touches a served route: **`/v1/images/variations`**. It was current at the
August pin, so it shipped for four months advertised as live. Now marked
`deprecated=True`, still served for direct callers, and already absent from the
Actions subset — the same treatment the Sora video routes got.

`/evals` is blocklisted in `/v1/proxy` (there is a test pinning it to 403), so its
deprecation changes nothing here. `/audio/*` is not served at all.

## Deprecation markers were out of sync

Seven served operations were deprecated upstream while the relay's own OpenAPI
document still advertised them as current:

```
POST   /v1/images/variations
GET    /v1/videos            POST /v1/videos
GET    /v1/videos/{video_id} DELETE /v1/videos/{video_id}
GET    /v1/videos/{video_id}/content
POST   /v1/videos/{video_id}/remix
```

All now marked. `tests/test_upstream_deprecations.py` pins the set, and asserts the
other two halves of the convention: deprecated routes stay *served* (deprecation is
not removal — that is what separated these from realtime, which was deleted because
it 404'd), and stay *out of* the Actions subset.

## Unchanged findings

The three served-but-absent paths are the same three as in August, all accounted
for: `/v1/images` and `/v1/videos/generations` are aliases that rewrite via
`upstream_path`, and `/v1/models/{model_id}` differs from OpenAI's
`/models/{model}` only in the parameter name.

## The /v1 trap, again

OpenAI's document omits `/v1` because its server URL is `https://api.openai.com/v1`.
A raw string comparison reports all 32 proxied paths as drift. `scripts/audit_upstream_paths.py`
strips the prefix and refuses to run unless a control path proves the comparison is
live.
