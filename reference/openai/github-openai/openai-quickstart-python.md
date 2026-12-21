---
source_id: gh_openai_quickstart_python
title: openai/openai-quickstart-python — Flask/script quickstart examples
category: github_reference
source_urls:
  - https://github.com/openai/openai-quickstart-python
retrieved_at: 2026-12-21
pinned_commit: ec8890d101bdc17d66512d94a76b5e7131d188a1
fetch_method: blobless clone (--depth 50 --filter=blob:none); README, requirements.txt, examples/* read locally (grep for API calls and models); deprecation dates from openai/openai-openapi @84a02f9
pull_status: fetched
verify: GitHub archive flag not checked (GitHub REST API not reachable from this session)
---

# openai/openai-quickstart-python

> Provenance: `fetched` 2026-12-21 at `ec8890d` (last commit **2024-02-29**). Whole history:
> 34 commits. Reference only, not vendored.

Small set of starter apps for the OpenAI Python SDK: `examples/chat-basic` (Flask app with
streaming Chat Completions), `examples/assistant-basic`, `examples/assistant-flask`
(Assistants with file upload UI), and `examples/assistant-functions`.

## Status: stale (untouched for almost 3 years)

- Pins **`openai==1.11.1`** (current is 3.74.1), `httpx==0.26.0`, `Flask==3.0.2`.
- Models: `gpt-3.5-turbo` / `gpt-3.5-turbo-0125` throughout.
- APIs: `client.chat.completions.create` (still served), plus **`client.beta.assistants.*` and
  `client.beta.threads.*`**. The spec @84a02f9 says the **Assistants API shut down 2026-08-26**,
  so three of the four examples cannot work. `assistant-flask` also uses
  `client.beta.assistants.files`, which earlier SDK versions had already removed.
- No Responses API, Conversations, file search or vector store examples.
- Whether GitHub marks it archived is **unverified**.

## Still a good starting point?

**No.** Only the README's basic Chat Completions snippet still runs (with a current model and
SDK). For a Python starting point use the openai-python README (`client.responses.create`)
or the live cookbook entries listed in `cookbook/openai-cookbook-selected.md`. For agents use
`agents-sdk/openai-agents-sdk.md`.

## Relevance to this relay

**None.** Its only connection is historical: these are the Assistants-era patterns the relay
deliberately does not forward (no `/v1/assistants` or `/v1/threads` routes).
