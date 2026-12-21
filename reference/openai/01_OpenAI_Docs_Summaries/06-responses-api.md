---
source_id: oa_docs_responses_api
title: Responses API
category: openai_docs
source_urls:
  - https://developers.openai.com/api/reference/resources/responses/methods/create/
  - https://platform.openai.com/docs/api-reference/responses
  - https://platform.openai.com/docs/guides/responses
  - https://github.com/openai/openai-openapi
  - https://developers.openai.com/api/docs/guides/agents-api/multi-agent
fetched: 2026-12-21
fetch_method: openai-openapi master @21ddab3 (info.version 2.3.0) fetched 2026-12-08 and parsed with python-yaml — resolved POST /responses -> CreateResponse (allOf), Response, ResponseStreamEvent, Tool, IncludeEnum, OutputItem/InputItem, BetaCreateResponse; diffed field-by-field against the July baseline spec (a327690, 2026-07-14). Model shutdown dates from the spec's model-deprecation notes. developers.openai.com / platform.openai.com still blocked to automated fetch here; no web-only facts added this pass. · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nE '^  /responses'  # expect 12 entries incl. ?beta=true variants
---

# Responses API

> Provenance: Request/response fields, tool types and stream events below are extracted from the openai-openapi spec at commit `21ddab3` (`info.version: 2.3.0`, fetched 2026-12-08) — `POST /responses` (`operationId: createResponse`, body `$ref CreateResponse`, 200 `$ref Response`) — and diffed against the 2026-07-14 baseline. Doc links inside the spec now point at `developers.openai.com/api/...` (were `platform.openai.com/docs/...`). Model availability is spec-derived; per-model tool support is not re-verified.

> **Update 2026-12-21 (spec @84a02f9):**
> - Spec example model is now **`gpt-6.2-sol`** for `POST /responses` and **`gpt-6.3-astra`** on the `Response` object and in `model` descriptions.
> - `prompt` (saved prompts) is now fully removed: it returns HTTP 400 with `error.code: saved_prompts_deprecated`.
> - `Tool` union: **added** `clock` (`ClockToolParam`, no options) and `video_read` (`ResponseVideoReadTool`: reads metadata, frames and audio from video references in user messages, with an `execution` setting). **Removed** `local_shell` (`LocalShellToolParam`); use the `shell` tool.
> - No request or response fields were added or removed; other changes are description text.

## What it is (vs Chat Completions)
The Responses API (`POST /v1/responses`) is OpenAI's recommended agentic primitive for new projects. Versus Chat Completions it: (a) takes a single flexible `input` (string or typed item list) instead of a `messages` array; (b) keeps server-side conversation state via `store` + `previous_response_id` (or `conversation`), so you don't resend history; (c) exposes OpenAI-hosted **built-in tools** (web search, file search, code interpreter, image generation, computer use, shell, MCP, programmatic tool calling) in the same call; and (d) returns a structured `output` array of typed items plus an SDK-only `output_text` convenience string. Chat Completions (`/chat/completions`) remains in the spec. For an OpenAI-hosted agent loop with managed sessions, the spec now also has a separate **Agents API** (`/agents/*`) — see `13-agents-sdk.md`.

## Endpoint & key request fields (from openai-openapi @21ddab3, verified 2026-12-08)
`POST /responses` body = `CreateResponse` (`allOf` `CreateModelResponseProperties` + `ResponseProperties` + inline). 35 top-level fields; **none removed since July, 6 added** (marked NEW).

Core input / model:
- `model` (`$ref ModelIdsResponses`) — spec example is now **`gpt-6.2-astra`**. Enum includes GPT-6 family (`gpt-6-astra`, `gpt-6.2-astra`, `gpt-6-sol`, `gpt-6.1-sol`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`, plus `-healthcare`/`-law`/`-cyber`/`gpt-6-rosalind` variants) alongside `gpt-5.5`, `gpt-5.5-pro`, `gpt-5.6-{sol,terra,luna}`.
- **Shutdowns (spec deprecation notes):** `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro` and `o3`, `o3-pro` shut down **2026-12-11**; `o1`, `o3-mini`, `o4-mini`, `gpt-4.1-nano` already shut down 2026-10-23; `gpt-4.1`/`gpt-4o` family 2027-01-14; `gpt-5.1` 2027-04-01.
- `input` (`$ref InputParam`), `instructions` (not carried across `previous_response_id` turns).

State / storage:
- `store` (default `true`), `previous_response_id` (exclusive with `conversation`), `conversation`, `metadata`.
- `prompt` (`$ref Prompt`) — **now `deprecated`**; saved prompts were scheduled to shut down 2026-11-30 (migrate to prompts in application code).
- NEW `storage_routing` (`StorageRoutingParam | null`) — routing for customer-hosted storage.

Tools:
- `tools`, `tool_choice`, `parallel_tool_calls` (default `true`), `max_tool_calls`.

Generation controls:
- `max_output_tokens` (int ≥16, includes reasoning tokens), `temperature`, `top_p`, `top_logprobs`, `text`.
- `reasoning.effort` enum is now `none | minimal | low | medium | high | xhigh | max` (**`max` added** since July); "not all reasoning models support every value".
- `truncation` (`auto|disabled`, default `disabled`) — **now `deprecated`**.
- `background` (default `false`); NEW `background_options` = `{completion_window: soonest|2h|8h, continuation_id}` — `2h`/`8h` are discounted and require `background: true`, standard processing, non-streaming.
- `service_tier` enum: `auto | default | flex | scale | priority | fast | ultrafast` (`fast` is reported back as `priority`; `ultrafast` is access-controlled, currently `gpt-5.6-sol`).
- Caching: `prompt_cache_key`; `prompt_cache_retention` (`in_memory|24h`) **now `deprecated`** in favour of NEW `prompt_cache_options` = `{ttl: 30m|12h, mode: implicit|explicit, prewarm, comparison_response_id}` (gpt-5.6+; explicit breakpoints via `prompt_cache_breakpoint` on content blocks). See `16-prompt-caching.md`.
- NEW `moderation` (`{model, policy}` | null) — run moderation on input and output.
- NEW `image` (`{context_compression: auto|enabled|disabled}`).
- NEW `access_programs` (`{cyber: standard|daybreak_blue|daybreak_red}`).
- `safety_identifier`, `user` (deprecated), `context_management`.

Streaming / output selection:
- `stream`, `stream_options`, `include` — `IncludeEnum` unchanged: `file_search_call.results`, `web_search_call.results`, `web_search_call.action.sources`, `message.input_image.image_url`, `computer_call_output.output.image_url`, `code_interpreter_call.outputs`, `reasoning.encrypted_content`, `message.output_text.logprobs`.

Subpaths: `/responses/{response_id}` (GET/DELETE), `/{id}/cancel`, `/{id}/input_items`, `/responses/input_tokens`, `/responses/compact`. **NEW:** each also has a `?beta=true` twin (`operationId: beta_*`) that accepts header `openai-beta: responses_multi_agent=v1`; `POST /responses?beta=true` takes `BetaCreateResponse` = `CreateResponse` + `multi_agent: {enabled, max_concurrent_subagents (default 3)}` for server-hosted multi-agent execution (output items carry an `agent` tag; `multi_agent_call_output` items).

## Response object & streaming events (from spec)
`Response` key fields: `id`, `object` (`response`), `created_at`, `completed_at`, `status` (`completed|failed|in_progress|cancelled|queued|incomplete` — unchanged), `error`, `incomplete_details.reason` (now `max_output_tokens|max_messages|content_filter|steered`; `steered` = stopped after a WebSocket `response.steer`), `output`, `output_text`, `usage`. NEW on `Response`: `tool_usage` (hosted-tool usage separate from model `usage`), `prompt_cache_diagnostics`, `input_transformations` (reasoning inputs withheld from the model), plus echoes of `access_programs`, `image`, `moderation`, `prompt_cache_options`.

New item types: output `program`, `program_output`, `additional_tools`; input `program`, `program_output`, `compaction_trigger`.

Streaming: `ResponseStreamEvent` now has **59** event types (53 in July; none removed). Lifecycle: `response.created`, `.in_progress`, `.completed`, `.failed`, `.incomplete`, `.queued`. Item/content: `response.output_item.added|done`, `response.content_part.added|done`, `response.output_text.delta|done`, `response.output_text.annotation.added`, `response.refusal.*`, `response.reasoning_text.*`, `response.reasoning_summary_text.*`, `response.reasoning_summary_part.*`, `response.function_call_arguments.*`, per-tool `response.{web_search_call,file_search_call,code_interpreter_call,image_generation_call,mcp_call,mcp_list_tools,custom_tool_call_input}.*`, `response.output_audio*`. **Added since July:** `response.compaction.compacting`, `response.shell_call_command.added|delta|done`, `response.shell_call_output_content.delta|done`. Every event carries `sequence_number`.

## Built-in tools usable via Responses (verify per model)
`Tool` is a `oneOf` on `type`. Spec @21ddab3 values: `function`, `custom`, `file_search`, `web_search` (+ `web_search_2025_08_26`), `web_search_preview` (+ `_2025_03_11`), `code_interpreter`, `image_generation`, `computer`, `computer_use_preview`, `local_shell`, `shell`, `apply_patch`, `mcp`, `namespace`, `tool_search`, and **NEW `programmatic_tool_calling`** (no options beyond `type`; the model emits a `program` item whose `code` is "JavaScript source executed by programmatic tool calling", with a `fingerprint` that must be round-tripped, then a `program_output`).
Correction vs July file: the shell tool's `type` is `shell` (schema name `FunctionShellToolParam`), not `function_shell`; `computer` (GA computer tool) was already present and is now listed. Note `computer-use-preview` model shut down 2026-07-23 per spec. Per-model tool availability is not spec-guaranteed.

## Relevance to this repo (relay passthrough; /v1/responses)
`app/routes/responses.py` (`APIRouter(prefix="/v1")`) forwards `POST /v1/responses` (JSON body via `forward_openai_method_path`, else raw `forward_openai_request`), plus `GET /responses/{id}`, `/cancel`, `/input_items`. Its `/v1/responses/compact` is a pass-through of upstream `/responses/compact` (fixed 2026-12-08; it was a local adapter that called plain `/v1/responses`). `app/routes/proxy.py` allowlists `/v1/responses/input_tokens` and `DELETE /v1/responses/{id}`. Because forwarding copies inbound query params and non-hop-by-hop headers, the `?beta=true` + `openai-beta` variants should pass through — **not tested**. The relay must preserve `stream`, `tools`, `store`, `previous_response_id`, `input`, `instructions`, and SSE event shapes untouched (`app/api/sse.py`). There is no checked-in OpenAPI mirror (`schemas/openapi.yaml` no longer exists; Actions schema is generated in `app/api/tools_api.py`). `DEFAULT_MODEL` is `gpt-5.5` (`app/core/config.py`, `render.yaml`) — not affected by the 2026-12-11 `gpt-5`/`o3` shutdowns, but caller-supplied `gpt-5*`/`o3*` IDs will start failing upstream.

## Verify / TODO
- Re-run the verify grep and re-diff `CreateResponse` / `Response` / `ResponseStreamEvent` / `Tool` on the next pass; `info.version` is still `2.3.0` despite large changes, so don't rely on it as a change signal.
- Test `?beta=true` + `openai-beta: responses_multi_agent=v1` through the relay.
- Not expanded: `InputParam`, `OutputItem`, `ResponseTextParam`, `ToolChoiceParam`, `ResponseUsage`, `ResponseToolUsage`, `PromptCacheDiagnostics`, WebSocket steering events.
