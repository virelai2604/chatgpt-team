# OpenAI Workspace Priority References

Last verified: **2026-12-21**

## Purpose

Curated official OpenAI references relevant to the ChatGPT Team relay, local retrieval architecture, recurring eval maintenance, Agent Skills, MCP planning, and deployment controls.

This is a navigation document only. It does not replace live official documentation and must not be treated as proof of current API behavior.

Checked against the refreshed summaries in `reference/openai/01_OpenAI_Docs_Summaries/`. Links marked *(not fetched)* follow OpenAI's URL pattern but were not confirmed; `developers.openai.com` blocks automated fetch.

## Change Detection

- https://developers.openai.com/api/docs/changelog
- https://developers.openai.com/api/docs/deprecations
- https://developers.openai.com/api/docs/guides/latest-model

## Models and Prompting

- https://developers.openai.com/api/docs/models
- https://developers.openai.com/api/docs/guides/model-selection
- https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra
- https://developers.openai.com/api/docs/guides/prompting
- https://developers.openai.com/api/docs/guides/model-guidance

## Responses and Retrieval

- https://developers.openai.com/api/docs/api-reference/responses
- https://developers.openai.com/api/docs/guides/migrate-to-responses
- https://developers.openai.com/api/docs/guides/conversation-state
- https://developers.openai.com/api/docs/guides/context-management
- https://developers.openai.com/api/docs/guides/compaction
- https://developers.openai.com/api/reference/resources/responses/methods/compact — the relay's `/v1/responses/compact` passes through to this
- https://developers.openai.com/api/docs/guides/prompt-caching
- https://developers.openai.com/api/docs/guides/tools
- https://developers.openai.com/api/docs/guides/tools-file-search
- https://developers.openai.com/api/docs/guides/retrieval
- https://developers.openai.com/api/docs/api-reference/vector-stores

## Evals Migration

The hosted OpenAI Evals API/dashboard shut down on 2026-11-30.
The graders endpoints (`/fine_tuning/alpha/graders/*`) followed when self-serve
fine-tuning shut down on 2026-12-15.
Keep these links for migration/reference only.

- https://developers.openai.com/api/docs/guides/evals
- https://developers.openai.com/api/docs/deprecations

## Skills, Tools, and MCP

- https://developers.openai.com/api/docs/guides/tools-skills
- https://developers.openai.com/api/docs/mcp
- https://developers.openai.com/api/docs/guides/tools-connectors-mcp
- https://developers.openai.com/api/docs/guides/tools-remote-mcp
- https://developers.openai.com/api/docs/guides/tools-tool-search
- https://developers.openai.com/api/docs/guides/tools-programmatic-tool-calling
- https://developers.openai.com/api/docs/guides/secure-mcp-tunnels
- https://developers.openai.com/api/docs/guides/agents/orchestration
- https://developers.openai.com/api/docs/guides/agents/guardrails-approvals

## Operations and Governance

- https://developers.openai.com/api/docs/guides/production-best-practices
- https://developers.openai.com/api/docs/guides/deployment-checklist
- https://developers.openai.com/api/docs/guides/rbac
- https://developers.openai.com/api/docs/guides/your-data
- https://developers.openai.com/api/docs/guides/rate-limits
- https://developers.openai.com/api/docs/guides/cost-optimization

## ChatGPT Workspace and Product Surface

- https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq — Custom GPTs retire 2026-12-11; Actions do not migrate
- https://help.openai.com/en/articles/20001256-plugins-in-chatgpt

- https://help.openai.com/en/articles/10169521-projects-in-chatgpt
- https://help.openai.com/en/collections/3742473-chatgpt
- https://help.openai.com/en/collections/5688074-chatgpt-enterprise-and-edu
- https://help.openai.com/en/articles/6825453-chatgpt-release-notes

## Platform and API Surface

- https://developers.openai.com/api/docs/overview
- https://developers.openai.com/api/docs/api-reference
- https://platform.openai.com/docs/overview
- https://platform.openai.com/docs/api-reference

## Embeddings

- https://developers.openai.com/api/docs/guides/embeddings
- https://developers.openai.com/api/docs/api-reference/embeddings

## Agents SDK

- https://developers.openai.com/api/docs/guides/agents/sdk
- https://developers.openai.com/api/docs/guides/agents/quickstart
- https://openai.github.io/openai-agents-python/
- https://github.com/openai/openai-agents-python

## SDKs and CLI

- https://developers.openai.com/api/docs/libraries
- https://github.com/openai/openai-python
- https://github.com/openai/openai-agents-python
- https://github.com/openai/openai-agents-js

## Agents API (hosted)

A server-side product: agents, sessions, environments, memory stores and automations. It is separate from the SDK, and the relay does not forward `/v1/agents/*`.

- https://developers.openai.com/api/docs/guides/agents-api/overview
- https://developers.openai.com/api/docs/guides/agents-api/multi-agent
- https://developers.openai.com/api/docs/guides/agents-api/tools/vaults

## Plugins and Apps SDK

Since 2026-07-09 the docs live under `/plugins`, and apps are bundled into plugins. The relay's `/mcp` endpoint is the MCP server a plugin would point at.

- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/plugins/build/chatgpt-ui
- https://developers.openai.com/plugins/reference
- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/apps-sdk — legacy path; reported to redirect *(not fetched)*

## Realtime and Live

- https://developers.openai.com/api/docs/guides/realtime
- https://developers.openai.com/api/docs/api-reference/realtime
- https://developers.openai.com/api/docs/guides/realtime-webrtc — the supported browser pattern (the relay removed its realtime proxy)
- https://developers.openai.com/api/reference/resources/live/methods/create — the Live API (`/live/sessions`, SIP calls), separate from Realtime
- https://developers.openai.com/api/docs/guides/voice-sip

## API Keys, Projects, and Organizations

- https://platform.openai.com/api-keys
- https://platform.openai.com/settings/organization/general
- https://platform.openai.com/settings/organization/projects

## Maintenance Rule

- Verify links against live official documentation before implementation.
- Do not infer API behavior from URL presence alone.
- Do not add the complete raw URL inventory to this repository.
- Do not use this file to trigger automatic RAG rebuilds or re-indexing.

