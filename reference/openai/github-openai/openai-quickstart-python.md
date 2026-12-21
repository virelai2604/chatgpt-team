---
source_id: gh_openai_quickstart_python
title: openai/openai-quickstart-python — abandoned 2024 Flask quickstart apps
category: github_reference
source_urls:
  - https://github.com/openai/openai-quickstart-python
fetched: 2026-12-21
retrieved_at: 2026-12-21
fetch_method: shallow clone (--depth 1 --filter=blob:none), every file in the repo read directly
pull_status: fetched
source_url: https://github.com/openai/openai-quickstart-python
pinned_commit: ec8890d101bdc17d66512d94a76b5e7131d188a1
priority: P2
verify: nothing here needs re-verification — the repo has not moved since 2024-02-29. Do NOT copy its code; it targets the Assistants API, which was sunset 2026-08-26.
---

# openai/openai-quickstart-python

> Provenance: `fetched` 2026-12-21 at `ec8890d`. Reference only — not vendored.
> **Dormant: upstream's last commit is 2024-02-29** (a merge of PR #76,
> "add files UI"), nearly three years before this snapshot. Default branch is
> `master`, not `main`. No tags, no releases, no CI.

## What it is

Four small starter apps for the OpenAI Python SDK, two of them Flask web apps. The whole
repository is 15 files:

```
README.md  LICENSE  requirements.txt  .env.example  .gitignore
examples/chat-basic/            app.py + Flask templates/static
examples/assistant-basic/       assistant.py
examples/assistant-flask/       app.py + Flask templates/static
examples/assistant-functions/   functions.py
```

## Why it is of no use here — say this plainly

Three of the four examples target the **Assistants API**, which OpenAI sunset on
**2026-08-26** and no longer serves. The fourth (`chat-basic`) calls Chat Completions
with `model="gpt-3.5-turbo"`, a model that has been retired. `requirements.txt` is a
fully frozen 2024 lockfile pinning `openai==1.11.1`, `httpx==0.26.0`,
`pydantic==2.6.1`, `Flask==3.0.2` — four major versions behind the `openai>=3.0,<4.0`
this repo pins, and `httpx` rather than the `httpx2` the 3.x SDK uses.

So this is **a record, not a template.** Its value is negative evidence: if someone
points at "the official Python quickstart repo" as a pattern to copy, this file is the
answer. The maintained quickstart is the docs page
(`https://developers.openai.com/api/docs/quickstart`), summarised in
`reference/openai/01_OpenAI_Docs_Summaries/`, plus the live examples in
`openai/openai-cookbook` — and in this repo, `examples/agents/`.

## Relevance to this relay

**None.** Pinned so that the dormancy is on the record rather than rediscovered, and so
the pin manifest covers every repo the reference catalog names.
