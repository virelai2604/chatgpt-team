---
source_id: oa_docs_embeddings
title: Embeddings
category: openai_docs
source_urls:
  - https://platform.openai.com/docs/guides/embeddings
  - https://developers.openai.com/api/docs/guides/embeddings
  - https://github.com/openai/openai-openapi
  - https://github.com/openai/openai-cookbook
  - https://openai.com/index/new-embedding-models-and-api-updates/
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — /embeddings operation, CreateEmbeddingRequest/Response, Embedding — and diffed against the July baseline (a327690). Checked the spec's x-openai-enum-deprecations list for embedding models (none). Web-searched for any 2026 embedding model (none found). Pricing NOT re-verified this pass (developers.openai.com pricing page is 403/blocked); figures below are carried from 2026-07-12. · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nA2 'CreateEmbeddingRequest'  # then re-check pricing on the OpenAI pricing page (perishable)
---

# Embeddings

> Provenance: Endpoint shape, params, limits and model enum below are from the openai-openapi spec (`openapi.yaml`, master @21ddab3) fetched 2026-12-08 — unchanged in substance since July. Default dimensions and pricing were web-verified on **2026-07-12** and not re-checked (pricing host blocked); treat prices as stale until confirmed.

> **Update 2026-12-21 (spec @84a02f9):** `/embeddings` operation and fields unchanged. Description text now recommends `text-embedding-3-small` for general use, `text-embedding-3-large` for higher-quality retrieval, and re-embedding both corpus and queries when changing models. The alias `text-embedding-ada-002-v2` no longer appears in the spec.

## What it is
Embeddings turn text into a dense floating-point vector that captures semantic meaning: inputs whose vectors are close (cosine / dot-product) are semantically similar. They power semantic search, RAG, clustering, classification, recommendations, deduplication, and anomaly detection. A single POST to `/v1/embeddings` returns one vector per input. Cost is charged on **input tokens only**.

## Models, dimensions, pricing
No new embedding model as of 2026-12-08: the spec's `model` enum is still exactly `text-embedding-ada-002`, `text-embedding-3-small`, `text-embedding-3-large` (plus free-form string), and none carries a shutdown date in `x-openai-enum-deprecations`. A web search found no 2026 embedding-model announcement.

| Model | Default dims | Price /1M input tokens (as of 2026-07-12) | Batch API /1M | Notes |
|---|---|---|---|---|
| `text-embedding-3-small` | 1536 | ~$0.02 | ~$0.01 | Best default; spec example model |
| `text-embedding-3-large` | 3072 | ~$0.13 | ~$0.065 | Highest quality; largest vectors |
| `text-embedding-ada-002` | 1536 | ~$0.10 | ~$0.05 | **Legacy**; no `dimensions` support; not deprecated |

- `dimensions` is only honored by **`text-embedding-3` and later** (spec wording). ada-002 is fixed at 1536.
- Default dims and prices are web-sourced and perishable — verify on the live pricing page.

## Endpoint & params (from openai-openapi @21ddab3)
`POST /v1/embeddings` — operationId `createEmbedding`, request body `CreateEmbeddingRequest` (`additionalProperties: false`; required: `model`, `input`).

| Param | Type | Req? | Meaning |
|---|---|---|---|
| `model` | string | required | Model id, e.g. `text-embedding-3-small`. |
| `input` | string \| string[] \| int[] \| int[][] | required | Text or token arrays. Arrays: 1–2048 items. Max **8192 tokens per input** (all models), no empty string, and max **300,000 tokens summed across all inputs** per request. |
| `dimensions` | integer (`minimum: 1`) | optional | Truncate the output vector (text-embedding-3+). |
| `encoding_format` | `"float"` (default) \| `"base64"` | optional | base64 shrinks the wire payload. |
| `user` | string | optional | End-user id for abuse monitoring (docs link now points to safety identifiers). |

Response (`CreateEmbeddingResponse`): `{ "object": "list", "data": [ { "object": "embedding", "index": N, "embedding": ... } ], "model": "...", "usage": { "prompt_tokens": N, "total_tokens": N } }`. `embedding` is now typed explicitly as `number[]` **or** a base64 `string` depending on `encoding_format`. Sort by `index` to be safe.

Changes since July (spec): the operation gained a description and declared error responses — `400` (invalid input/params), `401` (missing/revoked key or unauthorized client IP), `403` (personal API org blocked by org policy), `429`, `500`, `503`; previously only `200` was declared. `object` fields changed from single-value `enum` to `const`. No param changes.

## The `dimensions` param (Matryoshka shortening)
The text-embedding-3 models were trained so a prefix of the vector is itself a usable embedding (OpenAI's Jan-2024 launch post). Passing `dimensions` (e.g. `1024` on 3-large) returns a shortened vector — smaller storage, faster search, a little less accuracy, no retraining. The spec's only bound is `minimum: 1`, and its own example request uses `"dimensions": 3`; the "256 floor" quoted in the July version of this file is **not** in the spec. Re-normalize (L2) truncated vectors if you need unit length. Vectors of different dims or models are **not comparable**.

## Relevance to this repo (examples/bifl embedders; /v1/embeddings passthrough is the relay's real-upstream test)
- **`examples/bifl/embed_openai.py`** — cloud embedder for the BIFL RAG index: `AsyncOpenAI().embeddings.create(model="text-embedding-3-small", input=batch)` with batching + a semaphore, writing 1536-dim vectors into a Chroma collection (`bifl_openai_3small`). Exposes `--dimensions`; cost estimate uses `$0.02/1M`. Reads `OPENAI_API_KEY` / `OPENAI_BASE_URL`, so it can go through the relay. Sibling `embed_bge_m3.py` is a **1024-dim** local model — separate collection, never mix. Batches must respect the 2048-item / 300k-token request caps above.
- **`app/routes/embeddings.py`** — `POST /v1/embeddings`; forwards the raw JSON body via `forward_embeddings_create()` in `app/api/forward_openai.py`. Pure passthrough, so `tests/test_local_e2e.py::test_embeddings_basic` (posts `text-embedding-3-small`, asserts `{"object":"list","data":[...]}`) is the relay's real-upstream sanity check.

## Verify / TODO
- Re-check all three prices on the live OpenAI pricing page — not re-verified since 2026-07-12.
- Per-model `dimensions` ceilings (1536 / 3072) are web-sourced; the spec gives only `minimum: 1`.
- Re-run the verify grep periodically for a new embedding model or an ada-002 shutdown date.
