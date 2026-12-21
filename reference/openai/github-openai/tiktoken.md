---
source_id: gh_tiktoken
title: openai/tiktoken — BPE tokeniser for OpenAI models
category: github_reference
source_urls:
  - https://github.com/openai/tiktoken
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), files read directly
pull_status: fetched
source_url: https://github.com/openai/tiktoken
pinned_commit: 79dc2c0533685b893616c78160b5d9e40876e724
priority: P2
verify: encoding names are model-specific and the model→encoding tables change with new models — read tiktoken/model.py (MODEL_TO_ENCODING / MODEL_PREFIX_TO_ENCODING) before hardcoding one
---

# openai/tiktoken

> Provenance: `fetched` 2026-12-21 at `79dc2c0`. Reference only — not vendored.
> Upstream's last commit is **2026-11-08** — slow-moving but alive, not dormant.
> Unchanged since the 2026-12-08 pin. Latest tag `0.14.0`.

Fast byte-pair-encoding tokeniser for OpenAI's models: Rust core (`src/`, `Cargo.toml`)
with Python bindings (`tiktoken/`, `pyproject.toml`), both at **version 0.14.0**.

```
src/                 Rust implementation
tiktoken/            core.py (the documented API), model.py, load.py,
                     registry.py, _educational.py
tiktoken_ext/        openai_public.py — the published encodings
Cargo.toml  pyproject.toml  setup.py  CHANGELOG.md  tests/  scripts/
```

```python
import tiktoken
enc = tiktoken.get_encoding("o200k_base")
assert enc.decode(enc.encode("hello world")) == "hello world"
enc = tiktoken.encoding_for_model("gpt-4o")   # model → encoding
```

## Model → encoding, as the repo actually records it

Read from `tiktoken/model.py` at this commit, not from memory:

| Model / prefix | Encoding |
|---|---|
| `gpt-5*`, `gpt-4.5-`, `gpt-4.1-`, `gpt-4o*`, `chatgpt-4o-`, `o1-`, `o3-`, `o4-mini-` | `o200k_base` |
| `gpt-oss-` | `o200k_harmony` |
| `gpt-4-`, `gpt-3.5-turbo`, `gpt-35-turbo` (Azure) | `cl100k_base` |
| `ft:gpt-4o` / `ft:gpt-4` / `ft:gpt-3.5-turbo` / `ft:davinci-002` / `ft:babbage-002` | inherit the base model's encoding |

Note what is **absent**: there is no GPT-6 entry. The newest model families named in the
tables are the GPT-5 series (added in 0.11.0, extended in 0.14.0 — "support looking up
more GPT-5 series models"). `encoding_for_model("gpt-6.2-sol")` has no table entry at
this commit, so do not assume it resolves. `o200k_base` is the right guess for anything
newer, but it is a guess until the table says so.

Recent releases (`CHANGELOG.md`): **0.14.0** — Python 3.15 wheels, more GPT-5 lookups;
0.13.0 — fancy-regex upgrade for a large performance win, BPE branch fixing pathological
input; 0.12.0 — Python 3.14 wheels, musllinux aarch64, free-threaded Python.

## Relevance to this relay

Still **none**. The relay is a transparent pass-through and never inspects request bodies
for length. This remains the library to reach for if that changes, i.e. if the relay ever
needs to reject oversized inputs before paying for an upstream round trip, budget or
report token usage per relay key, or truncate context on `/v1/responses/compact`.

The cost of adopting it is unchanged: a Rust-backed dependency in a service that
currently has none. Weigh that against letting OpenAI return the error. The newer
consideration is the table gap above — a local token count for a current model would be
computed with an encoding this library has not confirmed for it.
