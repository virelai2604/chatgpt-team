---
source_id: oa_docs_tools_connectors
title: Tools and Connectors
category: openai_docs
source_urls:
  - https://developers.openai.com/api/docs/guides/tools
  - https://developers.openai.com/api/docs/guides/tools-connectors-mcp
  - https://developers.openai.com/api/docs/guides/tools-programmatic-tool-calling
  - https://developers.openai.com/api/docs/guides/secure-mcp-tunnels
  - https://developers.openai.com/api/docs/guides/agents-api/tools/vaults
  - https://platform.openai.com/docs/guides/tools
  - https://platform.openai.com/docs/guides/tools-connectors-mcp
  - https://help.openai.com/en/articles/11487775-connectors-in-chatgpt
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml
fetched: 2026-12-21
fetch_method: Re-fetched openai-openapi master @21ddab3 (info.version 2.3.0, 129424 lines) and grepped the `Tool` oneOf, `MCPTool`, `ToolChoiceTypes`, `ImageGenTool`, `ProgrammaticToolCallingParam`, `CallableToolAllowedCaller` and `ProjectHostedToolPermissions` schemas directly; diffed paths against the 2026-07-14 baseline (a327690). Guide pages on developers.openai.com are still 403 to automated fetch, so their framing (programmatic tool calling, Secure MCP Tunnel, vaults, ChatGPT apps rename) comes from WebSearch snippets only. · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: web_verified
verify: Re-run `curl -s https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nE "^    (Tool|MCPTool|ToolChoiceTypes):" -A40` and confirm the `Tool` oneOf members, the (now deprecated) connector_id enum and the `tunnel_id`/`allowed_callers` fields still match this file.
---

# Tools and Connectors

> Provenance: tool `type` strings, connector IDs and MCP fields are quoted verbatim from the OpenAPI spec (openai-openapi `master` @21ddab3, fetched 2026-12-08). Human-facing framing comes from WebSearch snippets of developers.openai.com / help.openai.com (both 403 to automated fetch here). Spec doc links now point at `developers.openai.com/api/docs/guides/...`; the older `platform.openai.com/docs/guides/...` URLs are kept in `source_urls` for continuity.

> **Update 2026-12-21 (spec @84a02f9):**
> - `Tool` union gained `clock` and `video_read`, and lost `local_shell` (see `06-responses-api.md`).
> - `image_generation`: Sunburst and Flare now accept custom `WIDTHxHEIGHT` sizes (e.g. `1536x864`) and `xhigh` / `max` quality. Transparent backgrounds need a supported model such as GPT Image 2.6 Sunburst or Flare.
> - Image model shutdowns: `gpt-image-1` (2026-10-23, replacement now named as `gpt-image-2.6-sunburst` / `-flare`); `gpt-image-1.5` and `gpt-image-1-mini` (2026-12-01); `gpt-image-2` (2027-02-10). The relay's MCP `generate_image` defaults to `gpt-image-2.6-sunburst` (PR #81). A project without image-model access gets HTTP 403, seen live on 2026-12-09.
> - `MCPTool` unchanged.

## What it is

The **Responses API** runs an agentic loop in which the model can call one or more **built-in (hosted) tools**, custom **function** tools, and **remote MCP servers** within a single API request. Tools are passed in the request `tools:` array; each entry is discriminated by a `type` string. Separately, **ChatGPT product apps** (called "connectors" until OpenAI renamed them to "apps" on 2025-12-17, per the Help Center) are data-source integrations inside the ChatGPT app. The API side once mirrored a subset as `connector_id`s; that field is now **deprecated** in favour of `server_url` or a Secure MCP Tunnel (see below).

## Built-in API tools (verified 2026-12-08)

`Tool` union members (spec order): FunctionTool, FileSearchTool, ComputerTool, ComputerUsePreviewTool, WebSearchTool, MCPTool, CodeInterpreterTool, **ProgrammaticToolCallingParam** (new since July), ImageGenTool, LocalShellToolParam, FunctionShellToolParam, CustomToolParam, NamespaceToolParam, ToolSearchToolParam, WebSearchPreviewTool, ApplyPatchToolParam.

| tool `type` string | what it does | notes |
|---|---|---|
| `web_search` (also `web_search_2025_08_26`) | Includes live internet data in the response. | Current web search tool; dated variant is a pinned version. |
| `web_search_preview` (also `web_search_preview_2025_03_11`) | Earlier/preview web search tool. | Both variants still in the spec. |
| `file_search` | Makes contents of uploaded files (vector stores) queryable for retrieval. | Requires `vector_store_ids`; ties into the Vector Stores API. |
| `code_interpreter` | Model writes and runs Python in a sandboxed container. | Requires a `container` field. |
| `computer` / `computer_use_preview` | Computer-use tool ("A tool that controls a virtual computer"). | `computer_use_preview` requires `environment`, `display_width`, `display_height`. The `computer-use-preview` **model** shut down 2026-07-23 (deprecations list), so prefer `computer`. |
| `programmatic_tool_calling` | **New.** Hosted tool that lets the model write and run JavaScript (isolated V8 runtime) that orchestrates other tool calls; output adds a `program` item. | Opt each eligible tool in via `allowed_callers: ["direct" \| "programmatic"]` (enum `CallableToolAllowedCaller`; default direct). Per docs snippet, eligible types: function, custom, mcp, shell, code_interpreter. GA/beta status not confirmed. |
| `image_generation` | In-loop image generation/editing. | **Default model now `gpt-image-2.6-sunburst`** (was `gpt-image-1`); enum also lists `gpt-image-2.6-flare`, 2.5 sunburst/flare, `gpt-image-2`, `gpt-image-1.5`, `gpt-image-1-mini`, `chatgpt-image-latest`; `gpt-image-1` marked for replacement. |
| `mcp` | Calls tools on a remote MCP server. | See next section. |
| `local_shell` | Local shell tool. | `LocalShellToolParam`. |
| `shell` (FunctionShellToolParam) | Shell tool variant. | `type: shell`. |
| `custom` | Custom (free-form) tool. | Also has a `custom` tool-choice. |
| `namespace` | Namespaces a set of tools. | `NamespaceToolParam`. |
| `tool_search` | Lets the model discover/load deferred tool definitions (`defer_loading: true`) at runtime. | Deferred tools are not initially visible to programmatic tool calling. |
| `apply_patch` | Apply-patch tool (edit files via patches). | `ApplyPatchToolParam`. |
| `function` | Developer-defined function calling. | Standard function tool. |

`ToolChoiceTypes` (hosted-tool forcing) is unchanged: `file_search`, `web_search_preview`, `computer`, `computer_use_preview`, `computer_use`, `web_search_preview_2025_03_11`, `image_generation`, `code_interpreter`.

Org/project admins can now toggle hosted tools per project: `/organization/projects/{project_id}/hosted_tool_permissions` (`ProjectHostedToolPermissions`: `file_search`, `web_search`, `image_generation`, `mcp`, `code_interpreter`, each `{enabled}`). New usage endpoints `/organization/usage/file_search_calls` and `/organization/usage/web_search_calls` also appeared.

## Remote MCP / connectors

The `mcp` tool (schema `MCPTool`, `type: mcp`). Key fields (from spec):

- `server_label` (required) — label for the MCP server.
- `server_url` — URL of a remote MCP server. **One of `server_url`, `connector_id`, or `tunnel_id` must be provided** (was two options in July).
- `tunnel_id` — **new.** A **Secure MCP Tunnel** ID (`^tunnel_[a-z0-9]{32}$`). Per docs snippets, a customer-run `tunnel-client` makes outbound HTTPS to OpenAI so a private MCP server is reachable without inbound ports; works across supported OpenAI products, but public plugins still need a public HTTPS endpoint.
- `connector_id` — **now `deprecated: true`**: "deprecated for models released after September 1, 2026. Use `server_url` … or `tunnel_id`." Enum unchanged (verbatim): `connector_dropbox`, `connector_gmail`, `connector_googlecalendar`, `connector_googledrive`, `connector_microsoftteams`, `connector_outlookcalendar`, `connector_outlookemail`, `connector_sharepoint`.
- `authorization` — OAuth access token; your app runs the OAuth flow and passes it here.
- `headers`, `server_description`, `allowed_tools`, `require_approval` (`always`/`never`/filter; default `always`).
- `allowed_callers` — **new**; enables the server's tools for programmatic tool calling.
- `defer_loading` — **new**; makes the MCP tool discoverable via `tool_search` instead of loaded up front.

**Agents API vaults (new, beta).** `/vaults` and `/vaults/{vault_id}/credentials` store credentials "for MCP servers and OpenAI-hosted environments" used by the new hosted Agents API (`/agents/*`); per docs snippets, secret values are never returned on read, MCP auth types are `static_bearer` / `mcp_oauth`, and vaults only apply to `openai_hosted` environments (not app-run function tools). Not relevant to plain Responses API calls.

## ChatGPT product apps vs API tools (distinction)

- **ChatGPT apps** (formerly "connectors"; renamed 2025-12-17) are integrations inside the ChatGPT app — Google Drive, Gmail, GitHub, SharePoint, Microsoft Teams, Dropbox, Box, etc. Business has apps on by default; Enterprise/Edu off by default (admin-enabled). Since **2026-07-09** the app directory was migrated into the **plugin directory**; existing app connections were unaffected (Help Center). Google's file connectors are now unified under Google Drive. They are consumed by an end user chatting, not by developer code.
- **API built-in tools** (`web_search`, `file_search`, `code_interpreter`, `image_generation`, `computer`, `programmatic_tool_calling`, `mcp`, …) are configured per-request in the Responses API `tools:` array.
- **API connectors** (`mcp` + `connector_id`) were the bridge; with `connector_id` deprecated for post-2026-09-01 models, the forward path is your own `server_url` or a `tunnel_id`.

## Relevance to this repo (relay + agent examples)

- `examples/agents/relay_agent.py` and `agent_server.py` route through the relay at `https://ai.lafiel.me/v1` (OpenAI-compatible base URL). Those examples wire **custom function tools** (`multiply`, `is_prime` via the Agents SDK `@function_tool`), **not** built-in `file_search`/`web_search`. The relay is an OpenAI-compatible proxy, not an MCP server.
- `file_search`/vector-store usage lives in `examples/bifl/sync_vector_store.py` and `app/routes/bifl.py`, with notes in `reference/openai/file-search/openai-file-search.md`.
- If `ai.lafiel.me` is later exposed as an MCP endpoint, consume it via the `mcp` tool with `server_url: https://ai.lafiel.me/...` (or a `tunnel_id` if kept private) — never `connector_id`, which is deprecated and limited to the 8 OpenAI connectors.
- The relay forwards transparently, so the new `/agents/*`, `/vaults`, `/webhook_endpoints` paths are not served unless routes are added; check `app/routes/` before assuming coverage.

## Verify / TODO

- Confirm GA vs beta status and model support for `programmatic_tool_calling` and Secure MCP Tunnels (docs pages 403 here; facts above are from search snippets).
- Confirm which models count as "released after September 1, 2026" for the `connector_id` deprecation (presumably the GPT-6 family — unverified).
- Confirm whether `web_search` vs `web_search_preview` are both still accepted at request time.
- `developers.openai.com/api/docs/guides/tools` and `/tools-connectors-mcp` were NOT fetched (403) — re-pull for exact prose.
- Re-check the `Tool` oneOf on each spec refresh; `programmatic_tool_calling` is the newest member.
