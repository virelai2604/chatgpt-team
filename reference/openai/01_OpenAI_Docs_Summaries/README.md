# 01_OpenAI_Docs_Summaries

Official OpenAI documentation **evidence track**. Source-of-truth summaries of
OpenAI's own docs, kept honest about provenance so nothing here is mistaken for
a verbatim snapshot when it isn't.

## Sources (source-of-truth inputs)

- **@OpenAI Developers** — official OpenAI developer / API evidence
  (`developers.openai.com`, `platform.openai.com/docs`, `openai.com`).
- **@openai-docs** — official OpenAI documentation summaries
  (Help Center `help.openai.com`, Platform, API reference, Cookbook
  `github.com/openai/openai-cookbook`, and the official SDK/spec repos under
  `github.com/openai`).

## Verification policy (why this track exists)

OpenAI facts drift constantly. **Re-verify against the live source** whenever a
fact is:

- current / time-sensitive,
- model-specific (names, families, context windows),
- API-specific (endpoints, params, request/response shapes),
- pricing-related,
- availability / rollout-related,
- connector-related, or
- tool-related.

**Do not rely on old chat memory** for any of the above. Each summary carries a
`source_urls` list — open it and reconcile before acting on a
current/model/API/pricing/availability/connector/tool detail.

> Example of drift caught during authoring:
> - **2026-07-12:** the API flagship was **GPT-5.5**, and the **GPT-5.6** family
>   (Sol / Terra / Luna) had shipped.
> - **2026-12-08 refresh:** the **GPT-6** family (Astra / Sol / Terra / Luna) is
>   now in the spec, with `gpt-6.2-astra` as the example model. gpt-5, o3 and
>   others shut down 2026-12-11; gpt-4o and gpt-4.1 shut down 2027-01-14. Custom
>   GPTs (and with them Custom GPT Actions) retire 2026-12-11.
> - **2026-12-21 refresh:** `gpt-6.3-astra` (released 2026-12-11) is now the
>   spec's example model. Self-serve fine-tuning, graders included, shut down
>   2026-12-15. The graders line written on 2026-12-08 was already wrong
>   13 days later.
>
> Treat every model/pricing line as perishable.

## Provenance legend (`pull_status` in each file's frontmatter)

| status | meaning |
|---|---|
| `fetched` | Body derived from content actually retrieved this session (a fetchable GitHub source: SDK repo, `openai-openapi` spec, cookbook, examples). |
| `web_verified` | Doc site is not directly fetchable here, but key facts were confirmed via live web search on the authoring date. Still verify the exact wording at `source_urls`. |
| `summary_only` | Doc site blocked automated fetch (`platform`/`developers`/`help` return 403 from this environment). Body is a best-effort summary — **open `source_urls` in a browser and reconcile.** |

## Fetchability note (authoring environment, re-checked 2026-12-08)

- ✅ `raw.githubusercontent.com` / `github.com/openai/*` — fetchable.
- ❌ `platform.openai.com`, `developers.openai.com`, `help.openai.com`,
  `openai.com` — return HTTP 403 to automated fetch. Facts from these were
  cross-checked via web search (`web_verified`) or flagged `summary_only`.
- The 2026-12-08 refresh diffed `openai/openai-openapi` @21ddab3 against the
  July baseline @a327690 (162 → 261 paths, none removed), and checked SDK tags
  openai-python v3.66.0, openai-node v7.71.0, openai-agents-python v0.26.2 /
  v1.0.0-alpha.5, openai-agents-js v0.23.1.
- The 2026-12-21 refresh re-diffed `openai-openapi` @84a02f9 against @21ddab3
  (261 → 272 paths) at schema and field level, and checked openai-python 3.74.1,
  openai-node 7.80.0, openai-agents 0.28.0 / v1.0.0-alpha.7, @openai/agents
  0.24.0. Summaries 01, 04 and 12 were not re-checked and keep 2026-12-08.

## Contents

| # | File | pull_status (2026-12-08) |
|---|---|---|
| 01 | `01-chatgpt-projects.md` | `web_verified` |
| 02 | `02-chatgpt-capabilities-overview.md` | `web_verified` |
| 03 | `03-prompt-guidance.md` | `web_verified` |
| 04 | `04-agent-skills.md` | `fetched` |
| 05 | `05-openai-platform.md` | `fetched` |
| 06 | `06-responses-api.md` | `fetched` |
| 07 | `07-file-search.md` | `fetched` |
| 08 | `08-vector-stores.md` | `fetched` |
| 09 | `09-tools-and-connectors.md` | `web_verified` |
| 10 | `10-evals.md` | `fetched` |
| 11 | `11-embeddings.md` | `fetched` |
| 12 | `12-apps-sdk.md` | `web_verified` |
| 13 | `13-agents-sdk.md` | `fetched` |
| 14 | `14-realtime.md` | `fetched` |
| 15 | `15-api-keys-projects-organizations.md` | `fetched` |
| 16 | `16-prompt-caching.md` | `fetched` |
| 17 | `17-compaction.md` | `fetched` |

See `manifest.jsonl` for machine-readable provenance (one row per summary).
