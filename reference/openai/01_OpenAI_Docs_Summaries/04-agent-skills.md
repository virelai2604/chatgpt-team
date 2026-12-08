---
source_id: oa_docs_agent_skills
title: Agent Skills
category: openai_docs
source_urls:
  - https://github.com/openai/plugins
  - https://github.com/openai/skills
  - https://developers.openai.com/codex/skills
  - https://developers.openai.com/codex/plugins/build
  - https://agentskills.io
  - https://github.com/openai/openai-openapi
fetched: 2026-12-08
fetch_method: openai/plugins blobless clone @981b02c (2026-11-18) — README, .agents/plugins/{marketplace,api_marketplace}.json, .agents/skills/plugin-creator/{SKILL.md,agents/openai.yaml,references/plugin-json-spec.md}, plugins/notion/.codex-plugin/plugin.json, plugins/airtable/skills/airtable-overview/SKILL.md, full git tree for counts; openai/skills README via raw.githubusercontent.com (HEAD 49f948f); /skills endpoints and skill params from openai-openapi master @21ddab3. developers.openai.com still blocked to automated fetch — its guides are cited only as links found in the fetched READMEs.
pull_status: fetched
verify: git clone --depth 1 --filter=blob:none https://github.com/openai/plugins && cd plugins && git show HEAD:.agents/skills/plugin-creator/references/plugin-json-spec.md
---

# Agent Skills

> Provenance: Refreshed 2026-12-08 from `openai/plugins` @`981b02c` (last commit 2026-11-18) and the `openai/skills` README, both fetched directly; the API-side `/skills` resource is from `openai-openapi` @`21ddab3`. Skill invocation mechanics inside Codex (`/skills`, `$` mention) are still the July WebSearch reading of developers.openai.com — not re-verified.

## What it is
A "skill" is a folder with a required `SKILL.md` (YAML frontmatter + markdown instructions) plus optional bundled resources, loaded by an agent only when its `description` matches the task (or when invoked explicitly). The `openai/skills` README now frames it as an open format: "Agent Skills are folders of instructions, scripts, and resources that AI agents can discover and use… Write once, use everywhere", linking the **Agent Skills open standard** (`agentskills.io`). In Codex, skills are the *authoring* unit; **plugins** are the installable distribution unit that bundles skills (plus optional app/MCP integrations). Separately, the OpenAI API has a hosted **`/v1/skills`** resource so the same skill bundles can be mounted into containers and hosted agents (below).

## Current packaging (openai/plugins — Codex plugins)
README (unchanged structure since July): each plugin is `plugins/<name>/` with a **required** `.codex-plugin/plugin.json` and optional `skills/`, `.app.json`, `.mcp.json`, plugin-level `agents/`, `commands/`, `hooks.json`, `assets/`. Scale @981b02c: **62 plugins, ~540 `SKILL.md` files.**

**New since July — two marketplaces:** default `.agents/plugins/marketplace.json` (name `openai-curated`), and **`.agents/plugins/api_marketplace.json`** (name `openai-api-curated`; both display as "Codex official") — "API key login users have a separate marketplace". Marketplace entries: `name`, `source {source: "local", path}`, `policy {installation: NOT_AVAILABLE|AVAILABLE|INSTALLED_BY_DEFAULT, authentication: ON_INSTALL|ON_USE, products?}`, `category`. Personal marketplace lives at `~/.agents/plugins/marketplace.json`; repo/team at `<repo>/.agents/plugins/marketplace.json`.

**`plugin.json` fields** (`plugin-json-spec.md` @981b02c):
- Required: `name` (kebab-case; also the component namespace).
- Optional: `version`, `description`, `author {name,email,url}`, `homepage`, `repository`, `license`, `keywords`, `skills`, `hooks`, `mcpServers`, `apps`, `interface`.
- `interface`: `displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `websiteURL`, `privacyPolicyURL`, `termsOfServiceURL`, `defaultPrompt` (≤3 strings, ≤128 chars each), `brandColor`, `composerIcon`, `logo`, `screenshots` (PNG under `./assets/`). Real manifests also use `brandColorDark` / `logoDark` (seen in notion; not in the spec doc).
- Paths relative, starting `./`; `skills`/`hooks`/`mcpServers` supplement default discovery rather than replace it.

**Real manifest** (`plugins/notion/.codex-plugin/plugin.json`, now **v0.1.7**, was 0.1.5 in July): keys `name, version, description, author, homepage, repository, license, keywords, skills: "./skills/", apps: "./.app.json", mcpServers: "./.mcp.json", interface`. The July excerpt is stale (it lacked `homepage`/`repository`/`keywords`, and `author.name` is now "Notion").

**`SKILL.md` frontmatter** — `airtable-overview` unchanged: `name`, `description`, `license`, `metadata {version, author}`. The repo's own `plugin-creator` skill uses only `name` + `description`, so those two are the effective minimum.

**Skill folder layout (now verified from the tree, was WebSearch-only):** across `plugins/*/skills/*/`, the common subfolders are `references/`, `agents/` (`agents/openai.yaml`, ~500 occurrences), `scripts/`, `assets/`. `agents/openai.yaml` holds UI metadata, e.g. `interface: {display_name, short_description, default_prompt}`. All optional.

## Hosted skills in the API (openai-openapi @21ddab3)
`/skills` (`CreateSkill`, `ListSkills`), `/skills/{skill_id}` (get / delete / `UpdateSkillDefaultVersion`), `/skills/{skill_id}/content`, `/skills/{skill_id}/versions[/{version}[/content]]`. Create accepts JSON or multipart. Skills are attached by `{type: "skill_reference", skill_id, version?}` (version = integer or `latest`), inline (`{type: "inline", name, description, source}`), or local (`{name, description, path}`) on: container create (`CreateContainerBody.skills`), the shell tool's auto container, and **hosted Agents API environments** (`skills` by ID or inline ZIP, plus `plugins` as inline ZIP — new since July, see `13-agents-sdk.md`). The `/skills` paths themselves were already in the July spec.

## Deprecation note (openai/skills)
Re-checked 2026-12-08: still deprecated, not archived/removed. README banner: "**This repository is deprecated.** For current Codex skill and plugin examples, use the OpenAI Plugins repository… follow the Build plugins guide, which includes instructions for creating a skill-only plugin" (`developers.openai.com/codex/plugins/build`). The body still documents `.system` / `.curated` / `.experimental` folders and `$skill-installer` — legacy.

## Relevance to this repo (packaging bifl.search / M-One tools as a skill)
Candidate payloads: `examples/bifl/` (`embed_openai.py`, `embed_bge_m3.py`, `sync_vector_store.py`) and `examples/mone/` (`review_miner.py`).
- **Codex route:** one plugin `plugins/<name>/.codex-plugin/plugin.json` with `"skills": "./skills/"`, two skill folders each with `SKILL.md` (`name` + a trigger-rich `description`) and the existing Python under `scripts/`; optional `agents/openai.yaml` for UI text. Register in a personal or repo `.agents/plugins/marketplace.json` with `policy` + `category`.
- **API route:** upload the same folder via `POST /v1/skills` and reference it by `skill_id` in a container or hosted-agent environment. The relay has no `/v1/skills` route today (not in `app/routes/` or the proxy allowlist).

## Verify / TODO
- [ ] Fetch developers.openai.com Codex skills + Build-plugins guides (blocked here) to confirm invocation syntax and whether `agents/openai.yaml` has more keys than `interface`.
- [ ] Confirm what API-key-login Codex users see vs ChatGPT-login users (two marketplaces now) before choosing where to publish.
- [ ] Check `agentskills.io` spec against `SKILL.md` frontmatter used here (not fetched this pass).
- [ ] Re-check `openai/skills` for archival.
