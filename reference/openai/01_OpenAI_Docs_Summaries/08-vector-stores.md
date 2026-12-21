---
source_id: oa_docs_vector_stores
title: Vector Stores
category: openai_docs
source_urls:
  - https://platform.openai.com/docs/api-reference/vector-stores
  - https://github.com/openai/openai-openapi
  - https://github.com/openai/openai-python
  - https://developers.openai.com/api/reference/resources/vector_stores
fetched: 2026-12-21
fetch_method: openai-openapi master @21ddab3 (info.version 2.3.0, ~4.4 MB) parsed with python-yaml on 2026-12-08; /vector_stores* paths and request/object schemas diffed against the 2026-07-14 baseline spec. SDK method names carried over from the July read of openai-python api.md and re-checked against this repo's examples/bifl/sync_vector_store.py; openai-python itself not re-read this pass (latest tag v3.66.0). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: python3 -c "import yaml;d=yaml.safe_load(open('openapi.yaml'));print([p for p in d['paths'] if p.startswith('/vector_stores')])"  # expect the 10 path keys behind the 16 operations below; check VectorStoreFileBatchObject.object const
---

# Vector Stores

> Provenance: Endpoint paths and request schemas below are from `openai/openai-openapi` `openapi.yaml` @`21ddab3` (fetched 2026-12-08). Diff vs July: **no path, operation or field added/removed**; one object-constant changed (file batch, see below); other edits are doc-link moves to `developers.openai.com` and `enum:[x]`→`const: x` / `nullable`→`type:[x,'null']` rewrites. Python SDK names cross-checked against this repo's `examples/bifl/sync_vector_store.py`.

> **Update 2026-12-21:** re-diffed against spec @84a02f9. All 15 vector-store schemas and the `/vector_stores*` operations are **unchanged**.

## What it is
Vector stores are server-managed containers of files that the `file_search` tool (and the Assistants / Responses APIs) query for retrieval-augmented generation. When files are attached, OpenAI chunks and embeds them server-side, so you upload prose (.md/.txt/.pdf) rather than pre-computed vectors. Objects are prefixed `vs_` (stores) and `vsfb_` (file batches).

## Endpoints (from openai-openapi @21ddab3, verified 2026-12-08 — unchanged since July)
Real paths and `operationId`s as they appear in the spec:

| Method | Path | operationId |
|---|---|---|
| GET  | `/vector_stores` | `listVectorStores` |
| POST | `/vector_stores` | `createVectorStore` |
| GET  | `/vector_stores/{vector_store_id}` | `getVectorStore` |
| POST | `/vector_stores/{vector_store_id}` | `modifyVectorStore` |
| DELETE | `/vector_stores/{vector_store_id}` | `deleteVectorStore` |
| POST | `/vector_stores/{vector_store_id}/file_batches` | `createVectorStoreFileBatch` |
| GET  | `/vector_stores/{vector_store_id}/file_batches/{batch_id}` | `getVectorStoreFileBatch` |
| POST | `/vector_stores/{vector_store_id}/file_batches/{batch_id}/cancel` | `cancelVectorStoreFileBatch` |
| GET  | `/vector_stores/{vector_store_id}/file_batches/{batch_id}/files` | `listFilesInVectorStoreBatch` |
| GET  | `/vector_stores/{vector_store_id}/files` | `listVectorStoreFiles` |
| POST | `/vector_stores/{vector_store_id}/files` | `createVectorStoreFile` |
| GET  | `/vector_stores/{vector_store_id}/files/{file_id}` | `getVectorStoreFile` |
| DELETE | `/vector_stores/{vector_store_id}/files/{file_id}` | `deleteVectorStoreFile` |
| POST | `/vector_stores/{vector_store_id}/files/{file_id}` | `updateVectorStoreFileAttributes` |
| GET  | `/vector_stores/{vector_store_id}/files/{file_id}/content` | `retrieveVectorStoreFileContent` |
| POST | `/vector_stores/{vector_store_id}/search` | `searchVectorStore` |

Base URL is `https://api.openai.com/v1` (spec examples call e.g. `.../v1/vector_stores/vs_abc123`). List endpoints take standard `limit`, `order`, `after`, `before` query params.

## Key params (expires_after, chunking_strategy, file batches)

**`CreateVectorStoreRequest`** — all fields optional:
- `file_ids`: array of File IDs, `maxItems: 500`.
- `name`: string.
- `description`: string.
- `expires_after`: `VectorStoreExpirationAfter`.
- `chunking_strategy`: `oneOf` auto / static (only applies if `file_ids` non-empty; defaults to `auto`).
- `metadata`: `Metadata`.

**`VectorStoreExpirationAfter`**, `required: [anchor, days]`:
- `anchor`: const `last_active_at`.
- `days`: integer, `minimum: 1`, `maximum: 365`.

**Chunking strategy** — `ChunkingStrategyRequestParam` is `oneOf`:
- `AutoChunkingStrategyRequestParam`: `{ "type": "auto" }`. Default; the spec states it "currently uses a `max_chunk_size_tokens` of `800` and `chunk_overlap_tokens` of `400`."
- `StaticChunkingStrategyRequestParam`: `{ "type": "static", "static": {...} }`. Inner `StaticChunkingStrategy` requires both:
  - `max_chunk_size_tokens`: integer, `minimum: 100`, `maximum: 4096`, default `800`.
  - `chunk_overlap_tokens`: integer, default `400`; "must not exceed half of `max_chunk_size_tokens`."

**`CreateVectorStoreFileBatchRequest`**: supply either `file_ids` (array, `minItems: 1`, `maxItems: 2000`) OR `files` (array of `{file_id, chunking_strategy?, attributes?}`, mutually exclusive with `file_ids`), plus optional batch-level `chunking_strategy` and `attributes`. Spec note: batches "reduce per-vector-store write request pressure" and are "recommended for multi-file ingestion."

**`UpdateVectorStoreRequest`** (modify): `name` (nullable), `expires_after` (nullable), `metadata`.

**Object constants** (response `object` field): `vector_store`, `vector_store.file`, `vector_store.search_results.page`, and **`vector_store.file_batch`** — the July spec had `vector_store.files_batch` (plural) on `VectorStoreFileBatchObject`; @21ddab3 it is `vector_store.file_batch`. Code that string-matches the batch `object` should accept both until confirmed against a live response.

Related new org endpoint (not under `/vector_stores`): `GET /organization/usage/file_search_calls` (file-search usage details).

## Python SDK usage (client.vector_stores.* — confirm)
Confirmed via `openai-python` `api.md` and this repo's working script. Namespace is `client.vector_stores` (openai>=1.21 flattened it off the old `client.beta`):
```python
from openai import OpenAI
client = OpenAI()

vs = client.vector_stores.create(name="bifl_distilled")   # -> vs.id "vs_..."

batch = client.vector_stores.file_batches.upload_and_poll( # helper: upload + attach + poll
    vector_store_id=vs.id, files=[open(p, "rb") for p in paths]
)
# batch.status ("completed"/...), batch.file_counts
```
Related helpers on `client.vector_stores.file_batches`: `create()`, `create_and_poll()`, `retrieve()`, `cancel()`, `poll()`, `list_files()`. `upload_and_poll` is a convenience wrapper (uploads Files, then calls the `file_batches` create + poll loop).

## Relevance to this repo (sync_vector_store.py creates one; prints BIFL_VECTOR_STORE_ID)
`examples/bifl/sync_vector_store.py` is the exact ingestion path:
- `client.vector_stores.create(name=args.name)` → captures `vs.id` (line 75).
- `client.vector_stores.file_batches.upload_and_poll(vector_store_id=vs_id, files=streams)` uploads distilled `.md` knowledge (line 84).
- Prints `BIFL_VECTOR_STORE_ID=vs_...` to paste into Render env (line 93). That env var turns on `/v1/bifl/search`, `/v1/bifl/fetch`, and the `agent_pro.py` `FileSearchTool` RAG path.
- App-side route `app/routes/vector_stores.py` is a pure catch-all pass-through (`/v1/vector_stores` + `/v1/vector_stores/{path:path}`, all methods); there is no local vector cache (`data/vector_stores/` does not exist in the tree).
- Doc string pins `openai>=3.0,<4.0` and reads `OPENAI_API_KEY` / `OPENAI_BASE_URL` from env.

## Verify / TODO
- Spec caps `file_ids` per store-create at 500 and file_batches at 2000; the older SDK helper docs sometimes cite 500 per batch — treat the spec's 2000 as authoritative but test large batches before relying on it.
- `expires_after.anchor` currently only supports `last_active_at`; no absolute-timestamp expiry.
- Direct search (`POST /vector_stores/{id}/search`) **is** wired: `app/routes/bifl.py` `POST /v1/bifl/search` calls it (see `07-file-search.md`); `sync_vector_store.py` only ingests.
- Confirm the `vector_store.file_batch` vs `.files_batch` object string against a live batch response.
- `platform.openai.com` / `developers.openai.com` still not fetchable; field defaults are spec-only. Re-verify against live docs when access is restored.

Sources: [openai-openapi openapi.yaml @21ddab3](https://github.com/openai/openai-openapi), [openai-python api.md](https://github.com/openai/openai-python/blob/main/api.md), [Vector stores API reference](https://developers.openai.com/api/reference/resources/vector_stores), [OpenAI Retrieval guide](https://platform.openai.com/docs/guides/retrieval)
