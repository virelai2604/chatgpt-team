---
source_id: oa_docs_chatgpt_capabilities
title: ChatGPT Capabilities Overview
category: openai_docs
source_urls:
  - https://openai.com/chatgpt
  - https://help.openai.com
  - https://help.openai.com/en/articles/6825453-chatgpt-release-notes
  - https://help.openai.com/en/articles/11391654-chatgpt-business-release-notes
  - https://help-lb.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt
  - https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex
  - https://help.openai.com/en/articles/11752874-chatgpt-agent
  - https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt
  - https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan
  - https://help.openai.com/en/articles/20001638-retiring-advanced-and-standard-voice-in-chatgpt
  - https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq
  - https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
  - https://help.openai.com/en/articles/11487775-connectors-in-chatgpt
  - https://openai.com/index/introducing-images-2-6/
  - https://openai.com/index/devday-2026-recap/
  - https://variety.com/2026/digital/news/openai-shutting-down-sora-video-disney-1236698277/
  - https://www.macrumors.com/2026/12/11/openai-gpt-6-3-astra/
  - https://www.marktechpost.com/2026/09/29/openai-launches-dots-always-on-gpt-6-astra-agents-that-work-from-their-own-cloud-computers/
fetched: 2026-12-21
fetch_method: WebSearch only (incl. domain-restricted searches on help.openai.com / openai.com). Direct fetch of openai.com / help.openai.com / chatgpt.com is still 403, so this is built from Help Center and openai.com titles/snippets surfaced in search, plus third-party corroboration where flagged. · 2026-12-21 — WebSearch for GPT-6.3 Astra (2026-12-11) and spec @84a02f9 model descriptions
pull_status: web_verified
verify: Open the linked help.openai.com articles and chatgpt.com/pricing to confirm plan gating, prices, limits and model names — these change monthly. Several items retire on 2026-12-11 (three days after this refresh); re-check after that date.
---

# ChatGPT Capabilities Overview

> Provenance: compiled 2026-12-08 from OpenAI Help Center / openai.com pages located via WebSearch (not directly fetchable here) plus third-party roundups; anything resting only on third-party sources is flagged "verify at source".

> **Update 2026-12-21 (web-verified only):** **GPT-6.3 Astra** became the ChatGPT flagship on **2026-12-11**, rolling out to Plus, Pro, Business, Edu and Enterprise. Coverage says it takes audio and video input directly. It is also in the API as `gpt-6.3-astra` (now the spec's example model, see `06-responses-api.md`). The Dec 11 retirements of custom GPTs and legacy voice were due the same day. Usage-limit and pricing claims come from secondary sources and are unverified.

## What it is
ChatGPT is OpenAI's consumer/enterprise assistant product (web, mobile, desktop) — distinct from the OpenAI API. Since **2026-07-09** it is organised around two modes, **Chat** (quick answers) and **Work** (an agent that turns a goal into finished deliverables), alongside **Codex** in the desktop app; OpenAI has said it plans to merge Chat and Work (no date). Tiers: Free, Go, Plus, Pro, Business, Enterprise, Edu (plus ChatGPT for Healthcare workspaces). The Team plan is now **ChatGPT Business** (the Help Center publishes "ChatGPT Business release notes"). Third-party pricing pages also list **Pro at $100 / $200 / $500** and a **Business Premium** seat — verify at chatgpt.com/pricing.

## Capabilities (verified 2026-12-08)
Plan cells are the fastest-changing part — treat as provisional.

| Capability | What it does | Plan / availability note |
| --- | --- | --- |
| Models | GPT-6 rolled out 2026-10-07: **GPT-6 Sol** for Plus/Pro/Business/Enterprise; Free/Go got **Luna** the next day (OpenAI pages disagree: GPT-6 Luna vs GPT-5.6 Luna). **GPT-6 Astra** is limited. Older models (e.g. GPT-5.6 Sol) stay selectable. | Help: "GPT-6 and other models in ChatGPT". GPT-6.1/6.2 in ChatGPT: third-party only. |
| Web search | Single-shot cited web lookups in chat. | Broadly available incl. Free; not re-verified. |
| Work (replaces agent mode) | Agentic multi-step tasks producing files/deliverables. **ChatGPT agent mode is no longer available**; Help points users to Work. | Event-triggered tasks require Work on Plus/Pro/Business/Enterprise/Edu (help 10291617), implying those plans; full gating unverified. Ref: help 20001275, 11752874. |
| Deep research | Multi-step cited research. Since 2026-09-09 also inside Work and Codex, drawing on the Work/Codex allowance rather than the Chat deep-research allowance. | Work/Codex integration: third-party reports — verify. |
| Dots (new) | Always-on personal agents, each with its own cloud computer/browser; reachable in ChatGPT, Slack, Teams; use plugins. Launched at DevDay 2026-09-29 on GPT-6 Astra. | Pro and Business Premium first; Plus (supported regions) added 2026-12-02 per release-notes coverage. Verify at source. |
| Scheduled tasks | Reminders, recurring work, monitoring; event-triggered tasks need Work. | Now incl. **Free and Go**. Active-task caps: Free/Go 3, Plus 5, Business/Edu 10, Pro/Enterprise 15. Ref: help 10291617. |
| Codex | Software-engineering agent; shares the desktop app with Chat/Work. | Eligible Plus, all Pro tiers, Business, Enterprise, Healthcare, Edu; **not Free or Go**. Ref: help 11369540. |
| Apps / plugins | "Connectors" renamed **apps** (2025-12-17); app directory migrated into the **plugin directory** (2026-07-09). Plugins bundle apps (MCP) + skills; directory shared with Codex; `@`-mention or auto-use. Plugins editable in ChatGPT (2026-12-03). | All plans can browse; availability by plan/workspace/role/region. Business apps on by default; Enterprise/Edu admin-enabled. |
| Custom GPTs | **Retiring 2026-12-11** (FedRAMP / approved deferrals: Feb 2027). New GPT creation ended 2026-10-26 for affected Enterprise workspaces. Migration → private plugin; **custom Actions don't migrate**. | Ref: help 20001519. |
| Voice | **GPT-Live** (launched July 2026) is the voice default. **Advanced and Standard Voice retire 2026-12-11**; live video/screen share stays on Advanced until GPT-Live supports them. | Ref: help 20001638. |
| Image generation | **Images 2.6** (2026-11-04): ~50% faster, GIF creation, reusable reference images; API models `gpt-image-2.6-flare` / `-sunburst`. | All tiers in ChatGPT, Work and Codex (per launch coverage). Ref: openai.com/index/introducing-images-2-6 |
| Video (Sora) | **Discontinued.** Shutdown announced 2026-03-24; app/web reportedly closed 2026-04-26, Sora API 2026-09-24. No video generation in ChatGPT. | Dates beyond the announcement are third-party — verify. |
| Canvas | Side-by-side document/code editing. | Not re-verified this refresh; status under Chat/Work unknown. |
| Memory | Persists facts/preferences across chats; project-only memory option in Projects. | Not re-verified this refresh. |
| Projects | Shared workspaces of chats + sources + instructions. | All plans incl. Free; see `01-chatgpt-projects.md`. |

## Notable recent changes (since 2026-07-12)
- 2026-07-09: Chat/Work split + desktop app; app directory → plugin directory; agent mode retired in favour of Work.
- July 2026: GPT-Live voice launched; Advanced/Standard voice retire 2026-12-11.
- 2026-09-29 DevDay: dots; plugin creator and redesigned plugin submission (third-party recaps).
- 2026-10-07: GPT-6 becomes the ChatGPT default.
- 2026-11-04: Images 2.6.
- 2026-12-11: custom GPTs and legacy voice modes retire.
- The July "GPT-5.6 flagship" note is superseded: GPT-5.6 Sol/Terra/Luna remain selectable, GPT-6 is the default.

## Relevance to this repo
This repo is an **API relay** whose primary consumer has been **Custom GPT Actions** (`/openapi.actions.json`). With custom GPTs retiring **2026-12-11** and Actions not migrating, the ChatGPT-side integration needs to move to an MCP server packaged as a plugin (see `12-apps-sdk.md`). ChatGPT features above (Work, dots, plugins, voice, images) are app features and are not API endpoints; conversely API models are not automatically in ChatGPT. "ChatGPT Team" in the repo name maps to today's **Business** plan.

## Verify / TODO
- Confirm plan lineup and prices at chatgpt.com/pricing (Pro tiers, Business Premium, Go price) — third-party only.
- Confirm Work and dots plan gating and the 2026-12-02 dots expansion at the release notes.
- Confirm Sora app/API shutdown dates on OpenAI's deprecations page.
- Re-check canvas, memory and web-search availability under the Chat/Work model.
- After 2026-12-11, confirm custom GPTs and legacy voice are actually gone and the Enterprise deferral date (FAQ has shown both 2027-02-11 and 2027-02-28).
