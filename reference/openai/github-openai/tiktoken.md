---
source_id: gh_tiktoken
title: openai/tiktoken — BPE tokeniser for OpenAI models
category: github_reference
source_urls:
  - https://github.com/openai/tiktoken
  - https://pypi.org/pypi/tiktoken/json
retrieved_at: 2026-12-21
pinned_commit: 79dc2c0533685b893616c78160b5d9e40876e724
fetch_method: blobless clone (--depth 50 --filter=blob:none); README, CHANGELOG.md, tiktoken/model.py and git log read locally; PyPI JSON
pull_status: fetched
verify: encoding names are model-specific and change with new models. Check encoding_for_model before hardcoding one. GPT-6 family names are not mapped as of 0.14.0
---

# openai/tiktoken

> Provenance: `fetched` 2026-12-21 at `79dc2c0` (last commit 2026-11-08). Reference only, not vendored.
> 9 commits since the previous pin `08a5f3b` (2026-05-24).

Fast byte-pair-encoding tokeniser for OpenAI models. Rust core with Python bindings
(`Cargo.toml` + `pyproject.toml`). **Active, low churn.**

- Current release: **0.14.0** (PyPI, 2026-08-17). Requires Python >=3.9. Wheels now cover
  Python 3.15 and Windows ARM64. The deprecated free-threading build was removed.
- License metadata moved to PEP 639 (HEAD, unreleased).

```python
import tiktoken
enc = tiktoken.get_encoding("o200k_base")
assert enc.decode(enc.encode("hello world")) == "hello world"
```

## Changes since the last pin

- **0.14.0, "Fail open for GPT-5 model tokenisers" (#596):** the prefix `gpt-5-` became
  `gpt-5`, so `gpt-5.x` names (for example `gpt-5.5`) now map to `o200k_base`. Lookup is
  still exact name first, then prefix, then `KeyError`.
- **Gap:** `tiktoken/model.py` has **no `gpt-6` entry**. `encoding_for_model("gpt-6.3-astra")`
  (the model the spec now names) raises `KeyError` at HEAD. Use `get_encoding("o200k_base")`
  explicitly. That the GPT-6 family actually uses `o200k_base` is **unverified**: OpenAI
  has not published it in this repo.
- Encodings shipped: `r50k_base`, `p50k_base`, `cl100k_base`, `o200k_base`, `o200k_harmony`
  (gpt-oss).

## Relevance to this relay

Currently **none**. The relay is a transparent pass-through and never inspects request
bodies for length. This is the library to reach for if that changes, that is, if the relay
ever needs to:

- reject oversized inputs before paying for an upstream round trip,
- budget or report token usage per relay key,
- truncate context on `/v1/responses/compact`.

Adding it means adding a Rust-backed dependency to a service that currently has none.
Weigh that against just letting OpenAI return the error. Given the GPT-6 mapping gap, any
use would have to name an encoding explicitly instead of relying on `encoding_for_model`.
