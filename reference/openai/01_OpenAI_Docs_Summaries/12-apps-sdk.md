---
source_id: oa_docs_apps_sdk
title: Apps SDK
category: openai_docs
source_urls:
  - https://developers.openai.com/apps-sdk
  - https://developers.openai.com/apps-sdk/reference
  - https://developers.openai.com/apps-sdk/build/mcp-server
  - https://developers.openai.com/apps-sdk/deploy/submission
  - https://developers.openai.com/plugins/build/chatgpt-ui
  - https://developers.openai.com/plugins/reference
  - https://developers.openai.com/plugins/build/plugins
  - https://developers.openai.com/plugins/build/extensions
  - https://developers.openai.com/plugins/deploy/submission
  - https://developers.openai.com/plugins/deploy/app-review
  - https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
  - https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq
  - https://github.com/openai/openai-apps-sdk-examples
fetched: 2026-12-08
fetch_method: Shallow-cloned github.com/openai/openai-apps-sdk-examples (HEAD 18cc38e, 2026-04-15 — no commits since) and grepped README + server sources for `_meta` keys, mime types, CSP and visibility. developers.openai.com (apps-sdk and the new /plugins docs) and help.openai.com are 403 to automated fetch here, so the Apps SDK -> plugins rename, submission flow and GPT retirement facts come from WebSearch snippets only.
pull_status: web_verified
verify: The Apps SDK docs are now published under developers.openai.com/plugins (old /apps-sdk URLs reportedly redirect, per third-party reports). Re-read /plugins/reference for the exact `_meta.ui.*` keys and /plugins/deploy/submission for the current review/publish flow.
---

# Apps SDK

> Provenance (2026-12-08): the official examples repo was cloned and grepped (unchanged since 2026-04-15). The developers.openai.com docs are 403 to automated fetch here; the July 2026 move from "apps" to **plugins**, the submission flow and the custom-GPT retirement were confirmed via WebSearch snippets of developers.openai.com and help.openai.com, not direct capture.

## What it is (MCP Apps in ChatGPT, now packaged as plugins)
The Apps SDK lets developers build apps that surface **inside ChatGPT**. Each app
is backed by a **Model Context Protocol (MCP) server** that exposes tools the
model can call; tool responses can carry metadata that ChatGPT uses to render
**UI components ("widgets")** in a sandboxed iframe. ChatGPT implements the open
**MCP Apps** standard for UI returned by an MCP server (developers.openai.com/plugins/build/chatgpt-ui).

**Changed since July:** on **2026-07-09** OpenAI migrated the in-ChatGPT App
Directory into a **Plugin Directory** (help.openai.com "Plugins in ChatGPT";
existing app connections unaffected). A **plugin** is the distributable package
and can bundle **apps** (MCP connections, optionally with UI) plus **skills**;
the directory is shared by **ChatGPT and Codex**. The developer docs now live
under `developers.openai.com/plugins/...`; the UI library is still
`@openai/apps-sdk-ui`. "Apps SDK" survives as the name of the MCP+UI layer.

## MCP server + tools (name/description/inputSchema/annotations)
An MCP server defines tools, optional server instructions, enforces auth,
returns data, and points render tools at a UI resource. Tools advertise JSON
Schema contracts (`inputSchema`, optionally output schemas) and optional
**annotations** (`readOnlyHint`, `destructiveHint`, `openWorldHint`). Core
capabilities: **list tools**, **call tools**, **return widgets** via metadata;
transports: SSE or streamable HTTP (examples README). Current docs recommend
splitting **data tools** from **render tools** — only the render tool carries the
UI link — and keeping tools useful without UI for clients that don't render it.

Official example servers (repo HEAD 18cc38e):
- `pizzaz_server_node/`, `pizzaz_server_python/` — list, carousel, map, shop/checkout views
- `solar-system_server_python/` — 3D solar-system widget
- `kitchen_sink_server_node/`, `kitchen_sink_server_python/` — full `window.openai` surface
- `shopping_cart_python/` — `_meta["widgetSessionId"]` keeps `widgetState` in sync
- `authenticated_server_python/` — authenticated tool calls
- `mcp_app_basics_node/` — MCP Apps fundamentals via `@modelcontextprotocol/ext-apps/server` (`registerAppTool`, `RESOURCE_MIME_TYPE`)
- `cards_against_ai_server_node/` — game example (resource-level CSP, `rules://` context docs)
- `src/` + `assets/`; build `pnpm run build`, serve `pnpm run serve`. MIT.

## UI widgets & _meta (visibility, csp) — RESOLVED
The July "two conventions" question is settled: **`_meta.ui.*` (MCP Apps standard)
is preferred; `openai/*` keys are compatibility aliases.**

- `_meta.ui.resourceUri` — links a render tool to its UI template (`ui://…`). Docs: "Prefer the MCP Apps standard key `_meta.ui.resourceUri`"; ChatGPT "also honors `_meta["openai/outputTemplate"]` as a compatibility alias." The examples README uses `_meta.ui.resourceUri` throughout.
- `_meta.ui.csp` — on the UI **resource** (not the tool): `connectDomains`, `resourceDomains` (examples), plus `frameDomains` per earlier docs snippets.
- `_meta.ui.visibility: ["app"]` — hides a tool from the model so only the widget can call it (verbatim in `mcp_app_basics_node/src/server.ts`). This is the **visibility** control the July TODO asked about.
- Resource mime type: the MCP Apps SDK constant `RESOURCE_MIME_TYPE` in newer examples; older examples still serve `text/html+skybridge` (9 occurrences). Use the constant rather than hard-coding.
- Legacy `openai/*` keys still present in examples: `openai/outputTemplate`, `openai/toolInvocation/*`, `openai/widgetAccessible`, `openai/widgetSessionId`. `openai/widgetCSP` / `openai/widgetDescription` / `openai/widgetPrefersBorder` were not found in the current examples.
- **New:** plugin **sidebar apps** — `_meta` on the MCP App tool registration adds a global sidebar entry that launches the app fullscreen, pointing at a registered UI resource URI (developers.openai.com/plugins/build/extensions; exact key not captured).

Widget-facing `window.openai` surface (README, unchanged): `toolInput`,
`toolOutput`, `displayMode`, `theme`, `widgetState`; host APIs `setWidgetState`,
`callTool`, `requestDisplayMode`, `openExternal`, `sendFollowUpMessage`.

## Publishing (plugins: workspace vs public directory)
- **Developer Mode / local**: build and test privately. Publishing a plugin to
  your **ChatGPT workspace** is separate from public submission and does not list
  it in the public directory.
- **Submission**: package the app as a **plugin** and submit the draft for review
  in the plugin submission portal ("Submit for review" + policy attestations);
  track **Review status** on the Plugins page; feedback arrives by email;
  rejections can be fixed and resubmitted or appealed. Publisher **identity
  verification** (individual or business, in the Platform Dashboard) is required.
- **Remote MCP review requirements**: publicly reachable HTTPS endpoint (no
  local/test endpoints) and a reviewer demo login **without MFA**.
- **Publish**: approval does not auto-publish — select **Publish** in the portal;
  it then appears in the directory shared by ChatGPT and Codex. Updates go through
  re-review and replace the previous version only when published.
- **Custom GPTs retire 2026-12-11** (standard; FedRAMP/approved deferrals later —
  the FAQ has given both 2027-02-11 and 2027-02-28). Migration turns a GPT into a
  private plugin (instructions → skill, knowledge → reference files);
  **custom Actions do not migrate** — rebuild as an MCP server / supported app.

## Relevance to this repo (ai.lafiel.me as MCP server; bifl.health/search/fetch as tools)
- **Custom GPT Actions are the relay's current consumer path and stop working
  2026-12-11** with GPT retirement. The forward path for `/openapi.actions.json`
  users is an MCP server packaged as a (workspace-private) plugin.
- **Status (2026-12-08): built.** `app/mcp_server.py` serves Streamable HTTP at
  `https://ai.lafiel.me/mcp` (stateless, JSON responses) with 7 tools: `search`,
  `fetch` (BIFL, in ChatGPT's search/fetch shape), `create_response`,
  `create_embedding`, `generate_image`, `list_models`, `relay_health`. Every tool
  carries `readOnlyHint: true` / `destructiveHint: false`, and calls the relay's own
  routes in-process. **Auth (updated 2026-12-08):** ChatGPT's "add custom MCP server"
  flow offers OAuth, no auth, or OAuth-or-none, and public remote plugin submissions
  do not support API keys or fixed bearer tokens. So `/mcp` now also accepts OAuth
  2.1 access tokens from the relay's own single-owner authorization server
  (`app/mcp_oauth.py`): dynamic client registration, PKCE (S256), RFC 8707
  resource, RFC 9728 protected-resource metadata, and a `WWW-Authenticate`
  challenge on 401. `Authorization: Bearer <RELAY_KEY>` still works for scripts.
- **ai.lafiel.me** would be the deployed **MCP server** — same role as the example
  `*_server_*` folders. A private server can instead sit behind a Secure MCP
  Tunnel, but public plugins still need a public HTTPS endpoint.
- **bifl `search` and `fetch`** map to **MCP tools** with `name`, `description`,
  `inputSchema`, and `annotations` (`readOnlyHint: true`; likely
  `openWorldHint: true`). They are data tools — no UI link needed.
- If a widget is added, use a separate render tool with `_meta.ui.resourceUri`, a
  `ui://` resource served with `RESOURCE_MIME_TYPE`, and `_meta.ui.csp` allowing
  only the domains it calls.
- For owner/team use, a workspace-published plugin suffices; public listing needs
  verification + review + explicit publish.

## Verify / TODO
- [ ] Read developers.openai.com/plugins/reference directly (403 here) for the full
      `_meta.ui.*` list and the sidebar-app key.
- [ ] Confirm the exact string value of `RESOURCE_MIME_TYPE` (ext-apps SDK) and
      whether `text/html+skybridge` is still accepted.
- [ ] Confirm the plan/role gating for workspace-published plugins and whether
      Plus/Pro personal accounts can share migrated plugins (community reports
      say link-sharing is limited — unverified).
- [ ] Confirm the old `/apps-sdk/*` → `/plugins/*` redirect (third-party reports
      only).
- [ ] Examples repo pinned at 18cc38e (2026-04-15); re-check before relying on code.
