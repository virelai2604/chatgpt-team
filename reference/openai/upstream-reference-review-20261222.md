# Official OpenAI reference reconciliation — 2026-12-22

Nine unique requested repositories, reviewed at immutable commits. These are reference pointers, not vendored code or dependency pins. Repository identity and historical README blob continuity were verified 9/9; exact historical commit continuity 8/9. The Agents SDK commit changed while README content remained identical. Candidate upstream refs with unverified compatibility stay on hold.

| Official repository | Retained commit | README Git blob | Applied engineering lesson |
|---|---|---|---|
| [openai/evals](https://github.com/openai/evals/tree/8eac7a7de5215c907fbddc30efdaf316913eccdd) | `8eac7a7de5215c907fbddc30efdaf316913eccdd` | `b6d57c76ee5b1361834b415ffbb63bb9c5f3ff68` | Separate fixed grader and gold labels from tuning inputs; preserve individual failures and rerun only independently predeclared holdouts. |
| [openai/openai-cookbook](https://github.com/openai/openai-cookbook/tree/e072c7cf5ba84d0a63ca509ecb797e194715c4e9) | `e072c7cf5ba84d0a63ca509ecb797e194715c4e9` | `a76d489711dfabe040cf8f635678d1a80584da83` | Use worked API, retrieval, retry and usage examples as test designs; pin inputs and measure outcomes; protect private text. |
| [openai/openai-agents-python](https://github.com/openai/openai-agents-python/tree/d89d342c9e3b16733e5767d33ada1012cb044fd6) | `d89d342c9e3b16733e5767d33ada1012cb044fd6` | `40f490c110cd584f7034bd221c6da37379fc41ff` | Assign disjoint tool permissions and work, collect manifest-backed worker evidence, explicit handoffs and a coordinator approval gate. No automatic tracing of private data. |
| [openai/openai-node](https://github.com/openai/openai-node/tree/9fbad3a85d5f6ed5c36a32d5e698636bf4bb9198) | `9fbad3a85d5f6ed5c36a32d5e698636bf4bb9198` | `8455594dbbc8665262ac2ca920d7675d0dc0abbe` | Use exact typed Requests/Responses/Realtime event fixtures; validate ordered stream/error propagation, timeouts, auth and retry bounds. |
| [openai/codex](https://github.com/openai/codex/tree/37c4a209808a03963c1d4384cd1c64c4d2bac26f) | `37c4a209808a03963c1d4384cd1c64c4d2bac26f` | `06b02fced7db972084bf0188cb03f60375b51c1c` | Use repository-scoped AGENTS.md, temporary isolated checkout, exact-head CI and explicit release authority. Preserve rollback receipts. |
| [openai/tiktoken](https://github.com/openai/tiktoken/tree/79dc2c0533685b893616c78160b5d9e40876e724) | `79dc2c0533685b893616c78160b5d9e40876e724` | `4f36c53743fda5da28b593169dafb65e75cd669d` | Estimate token budgets with explicit encoding/model mapping; fail closed for unknown mapping, test edge sizes, compare actual provider usage and keep spend ledgers. |
| [openai/openai-cli](https://github.com/openai/openai-cli/tree/2da68f91fdf2c82696ddd12b66fe58b7dab4210e) | `2da68f91fdf2c82696ddd12b66fe58b7dab4210e` | `16f69ac28de304f79abe36b8d1e28a2cacc35867` | Inspect executable identity, version and help before invocation. Prefer minimal read-only operations, strict JSON, bounded requests and no secret logging. |
| [openai/openai-openapi](https://github.com/openai/openai-openapi/tree/84a02f9accbb47ea4a377d271406f0e571c64bcb) | `84a02f9accbb47ea4a377d271406f0e571c64bcb` | `55fbb9cc61ba7959ac132802efa7f0637f0f33e7` | Pin spec and contract fixtures; check method, auth, request/response schema, error headers and streaming behavior, plus runtime acceptance. |
| [openai/openai-quickstart-python](https://github.com/openai/openai-quickstart-python/tree/ec8890d101bdc17d66512d94a76b5e7131d188a1) | `ec8890d101bdc17d66512d94a76b5e7131d188a1` | `9b5db87a59f9557e4265e5333f3a5d3b2c5295b7` | Reuse clean virtualenv setup and secret-handling patterns; replace deprecated endpoints/models only after comparing with present API reference. |

## Candidate updates held for compatibility review

- [openai/openai-agents-python candidate](https://github.com/openai/openai-agents-python/tree/9eb4e8379f905d91c9e71cdba70f9412d36304f2): README blob unchanged; runtime compatibility NOT PROVEN.
- [openai/codex candidate](https://github.com/openai/codex/tree/b8f3e6d9ac874b60daaae31998d45342d06bc2c6): README blob unchanged; runtime compatibility NOT PROVEN.

## Pinned API contract evidence

- [openai/openai-python @ 606208213935df7e5c6cea1f23547fc78d42bb9f](https://github.com/openai/openai-python/blob/606208213935df7e5c6cea1f23547fc78d42bb9f/api_reference/openapi.transformed.yml): 258 paths, 33 first-segment groups; SHA-256 `f04aa13189f1474223331d3e5297af37cd875b5ccd8b0ecd592a88b82738425d`.
- [openai/openai-python @ f8be693bd1fc2c8e4f2e2e8d4270f7b26f93ccb8](https://github.com/openai/openai-python/blob/f8be693bd1fc2c8e4f2e2e8d4270f7b26f93ccb8/api_reference/openapi.transformed.yml): 267 paths, 33 first-segment groups; SHA-256 `55dcc0d74f3cc63debc81f71f4796516ce1d6064691a1ec8531836f74207b086`.
- [openai/openai-openapi @ 84a02f9accbb47ea4a377d271406f0e571c64bcb](https://github.com/openai/openai-openapi/blob/84a02f9accbb47ea4a377d271406f0e571c64bcb/openapi.yaml): 272 paths, 33 first-segment groups; SHA-256 `44f9636d0d85d6545b2e21594fa2222f18094855d64397bcd2152d55aab93c6d`.

Structural comparison: 258 → 267 paths (+9, 0 removed); 32 newly deprecated operations; published OpenAPI spec has 272 path keys. A source-spec change is not proof of relay route availability, account entitlement, or model compatibility.

## Review and promotion boundary

- Keep historical snapshots and raw evaluation failures intact. Do not infer a new SDK or model is compatible merely from README equality.
- Use the official specification for contract tests, official runtime docs for behavior, and measured integration for acceptance.
- No package version, model, production config, source authority pin, scheduler, local/hosted corpus or Phase 5 change is authorized by this document.
- Historical narrative claims in PR #85 are not all independently verified; consult primary documentation before treating them as current.
