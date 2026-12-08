---
source_id: oa_docs_chatgpt_projects
title: ChatGPT Projects
category: openai_docs
source_urls:
  - https://help.openai.com/en/articles/10169521-projects-in-chatgpt
  - https://help.openai.com/en/articles/6825453-chatgpt-release-notes
  - https://help.openai.com/en/articles/11391654-chatgpt-business-release-notes
  - https://help.openai.com/en/articles/11487775-connectors-in-chatgpt
  - https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
  - https://openai.com/index/more-ways-to-work-with-your-team/
  - https://x.com/OpenAI/status/1963329936368046111
  - https://chatgpt.com/pricing/
fetched: 2026-12-08
fetch_method: WebSearch only (incl. domain-restricted searches on help.openai.com / openai.com). help.openai.com, openai.com and chatgpt.com still return 403 to automated fetch here, so facts come from Help Center / release-notes search snippets, not snapshots.
pull_status: web_verified
verify: Re-check per-plan file and collaborator caps, the Feb 2026 Sources tab and Aug 2026 memory-switch behaviour, and which apps can be added as project sources — all rollout facts that drift.
---

# ChatGPT Projects

> Provenance: web-verified via WebSearch on 2026-12-08 against Help Center snippets (Projects article, ChatGPT and Business release notes, Apps/Plugins articles). The primary pages are 403 to automated fetch here, so wording was confirmed indirectly, not snapshotted. Treat availability and numeric caps as perishable.

## What it is
Projects are workspaces in ChatGPT that keep everything for a long-running effort
in one place: grouped chats, reference **sources** (files, app content, saved
responses, notes), and custom instructions. Conversations started inside a
project share that context, so ChatGPT stays on-topic without re-priming each chat.

## Key facts (verified 2026-12-08)
- **Availability:** all plans including **Free** (the July "Free vs Go and above"
  conflict is resolved — the Projects help article now lists Free caps).
- **Per-project files / collaborators** (Projects help article):
  **Free = 5 files / 5 collaborators**, **Go and Plus = 25 / 10**,
  **Pro = 40 / 100**, **Business / Enterprise / Edu = 40 files**. The July
  "Plus 20 vs 25" conflict resolves to **25** on the current page; older pages and
  community posts still cite 20 (or a 10-file UI cap) — those predate it.
- **Sharing (changed):** sharing is **no longer Business/Enterprise/Edu-only** —
  consumer plans can share projects within the collaborator caps above. Owners
  choose "Only those invited" or "Anyone with a link"; workspace projects cap at
  **100** people regardless of invite type.
- **Customization:** custom **colors and icons**; projects can be **pinned** in the
  sidebar, and chats grouped by project (mid-2026).
- **Project-only memory:** opt-in; since **2026-08-14** unshared projects can switch
  between default and project-only memory without recreating the project. Shared
  projects are always project-only.

## How it works (sources, instructions, memory, project chats, apps)
- **Sources (changed Feb 2026):** projects use a tabbed layout — **Chats** and
  **Sources**. Files moved from Project settings into the Sources tab (sortable by
  date/name). Sources can also be added from **connected apps** (e.g. a Slack
  channel or Google Drive file/folder link), saved chat responses, or pasted notes.
- **Instructions:** per-project custom instructions steer all chats in the project.
- **Memory:** with project-only memory on, ChatGPT uses only that project's
  conversations for context and does not carry project content out of it.
- **Project chats / Work:** chats inherit the project's sources, instructions, and
  memory. Since July 2026 you can start a **Chat** conversation or a **Work** thread
  (ChatGPT's agentic mode) using project context; projects also appear in the
  desktop app. Voice conversations can reference a project's recent chats, sources
  and instructions (Aug 2026).
- **Apps (formerly "connectors"):** OpenAI renamed connectors to **apps** on
  2025-12-17, and on 2026-07-09 migrated the app directory into the **plugin
  directory** (existing connections unaffected). Business has apps on by default;
  Enterprise/Edu admins must enable them. The July list (Gmail, Google Calendar,
  Outlook, Teams, SharePoint, GitHub, Dropbox, Box) came from OpenAI's 2025 team
  post and was not re-verified per plan; Google file connectors are now unified
  under Google Drive.
- **Team tasks (Sept 2026):** recurring work (e.g. weekly project updates) can be
  shared with teammates as team tasks — reported in release notes / DevDay recaps;
  exact plan gating unverified.

## Relevance to this repo (ChatGPT Team Relay / BIFL)
Still a ChatGPT app feature, not an API:
- There is **no public REST API for Projects**. The new hosted Agents API
  (`/agents/*`, memory_stores, history_stores) is a separate developer surface and
  is **not** an API for ChatGPT Projects — don't conflate them.
- **Project-only memory** and **sources/apps** define what a project chat can see;
  useful background for data-boundary reasoning.
- If the team moves off Custom GPT Actions (retiring 2026-12-11), a project with the
  relay exposed as a workspace plugin/app is one plausible home for shared context —
  design choice, not an OpenAI recommendation.

## Verify / TODO
- Confirm Edu's file cap (one third-party source says 25; Help Center snippet groups
  it with Business/Enterprise at 40).
- Confirm which apps can be added as project **sources** per plan/admin settings.
- Confirm team-tasks plan gating and whether it is tied to Projects.
- Per-file size cap (512 MB is widely cited) and upload batch limit (10) are
  third-party only — not confirmed at source.
- All above are availability/rollout/app facts — re-check live before use.
