---
source_id: oa_docs_keys_projects_orgs
title: API Keys / Projects / Organizations
category: openai_docs
source_urls:
  - https://platform.openai.com/docs/guides/production-best-practices
  - https://platform.openai.com/settings
  - https://help.openai.com
  - https://github.com/openai/openai-python
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml
  - https://developers.openai.com/api/reference/administration
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — all /organization/* paths (diffed vs July baseline a327690), role enums on User/ProjectUser/ProjectServiceAccount, API-key create/update bodies, spend-limit, workload-identity, data-retention, model/hosted-tool permission schemas. Headers and env vars confirmed from openai-python main src/openai/_client.py (v3.66.0). Best-practice prose not re-fetched (platform/help.openai.com 403); carried from 2026-07-12 web verification. · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-python/main/src/openai/_client.py | grep -nE "OpenAI-Organization|OpenAI-Project|OPENAI_ORG_ID|OPENAI_PROJECT_ID|OPENAI_ADMIN_KEY|workload_identity"; curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -E '^  /organization' | sort -u
---

# API Keys / Projects / Organizations

> Provenance: Header names and SDK env vars are byte-for-byte from openai-python `_client.py` (v3.66.0, fetched 2026-12-08). Roles, key scopes, admin endpoints and their schemas are from the openai-openapi spec (@21ddab3) the same day. The best-practices section is still web-verified from 2026-07-12 (doc hosts 403 to automated fetch).

> **Update 2026-12-21 (spec @84a02f9):** new admin endpoints:
> - **API-key expiry policy:** `GET /organization/api_key_expiry_policy` and the project version. A null maximum means no expiry is required; projects can set a stricter limit.
> - **Text watermarking:** `GET`/`POST /organization/text_watermarking` and the project version. Only for organizations enabled for it; others get 403 `text_watermarking_unavailable`.
> - **Organization webhook endpoints:** `/organization/webhook_endpoints` (+ `rotate_secret`, `test`) and `/organization/webhook_event_types`. These are the org-level counterparts of the project-level `/webhook_endpoints`.

## What it is (Org > Project > Key hierarchy)
- **Organization** — top-level account (`org-...`): billing, members, org-wide roles, and now org-level spend limit, data retention, service tiers and key-creation policy.
- **Project** — workspace inside an org (`proj_...`) isolating API keys, service accounts, members, files, rate/usage limits, and model/tool permissions.
- **API key** — created **inside a project**; carries that project's limits, permissions and billing attribution.

The spec's API-key settings distinguish two key kinds: **user-owned project keys** and **service-account keys**; an org can now disallow creation of either (`/organization/api_key_settings`).

## API keys (scopes, service accounts, roles)
**Scopes (spec, `Update project API key`, new since July):** `POST /organization/projects/{project_id}/api_keys/{api_key_id}` updates `scopes`, `expires_in_seconds` and `spend_limit` on an existing key (incl. service-account keys). Per the spec: an **empty `scopes` array means All permissions** (not none); `["api.all.read"]` is read-only; specific scopes like `["api.files.read"]` give restricted access. Same identifiers as the dashboard. These map to the dashboard's All / Read Only / Restricted labels.

**Service-account keys (spec, new):** `POST /organization/projects/{project_id}/service_accounts/{service_account_id}/api_keys` mints an additional key for an existing service account with `name`, `scopes`, `expires_in_seconds` (1 s – 1 year) and a monthly `spend_limit` (USD cents). The response contains the unredacted `value` once. In the July spec the only way to get a service-account key was the `api_key` returned when creating the service account.

**Per-key spend limits:** monthly hard limit in USD cents (`interval: month`, `currency: USD` only).

**Roles (spec enums/descriptions):**
- Organization users: `owner` or `reader`.
- Project users: `owner` or `member`. Project service accounts: `owner`, `member` or `none`.
- Custom roles also exist (`/organization/roles`, `/organization/groups/{id}/roles`, `/projects/{id}/roles`, …) — the four built-in names are not exhaustive.

## New admin controls (since July, all `AdminApiKeyAuth`)
| Endpoint(s) | Purpose (spec summary) |
|---|---|
| `/organization` (GET/POST) | Read/update the org bound to the admin key (`organization.read` / `.write`). |
| `/organization/api_key_settings` | Allow/disallow creating user-owned project keys and service-account keys. |
| `/organization/spend_limit`, `/organization/projects/{id}/spend_limit` | Hard monthly spend limit (cents, USD), optional email notification. |
| `/organization/spend_alerts`, `/organization/projects/{id}/spend_alerts` | Spend alerts CRUD. |
| `/organization/service_tier_settings`, `/organization/projects/{id}/service_tier_settings` | Which tiers are enabled; project default tier. `ServiceTierEnum` gained **`fast`** (`auto, default, fast, flex, priority`). |
| `/organization/projects/{id}/model_permissions` | `allow_list` / `deny_list` of model IDs. |
| `/organization/projects/{id}/hosted_tool_permissions` | Enable/disable `file_search`, `web_search`, `image_generation`, `mcp`, `code_interpreter` per project. |
| `/organization/data_retention`, `/organization/projects/{id}/data_retention` | Retention type: `zero_data_retention`, `modified_abuse_monitoring`, `enhanced_zero_data_retention`, `enhanced_modified_abuse_monitoring`. |
| `/organization/external_keys` (+ `/validate`) | Register customer-managed KMS keys (AWS/GCP/Azure/OCI; AWS shape: role ARN + KMS ARN). |
| `/organization/external_storage` (+ `/validate`) | Customer-managed storage per project (AWS/Azure/GCP/OCI/custom endpoint). |
| `/organization/workload_identity_providers` (+ `/federation_rules`) | Register an **OIDC** provider (issuer, audience, JWKS) and bind token attributes to a project service account with default or restricted scopes — **keyless** service-account auth. |
| `/organization/health/alert_rules`, `/organization/projects/{id}/health/alert_rules`, `.../health/alerts/{id}` | Alerts on error rate, prompt-cache hit rate, rate-limit utilization, service-tier fallback; alert snapshots kept 30 days. |
| `/organization/usage/{decisions,file_search_calls,web_search_calls}` | New usage breakdowns. |

Project-key (not admin) endpoints also new: `/webhook_endpoints` (+ `rotate_secret`, `test`), `/webhook_event_types`, and `/vaults` (+ credentials; secrets write-only, for Agents tools).

## Request headers & SDK auth
Every call authenticates with a bearer token; org/project may be pinned via headers. From openai-python `_client.py` `default_headers`:

```
Authorization: Bearer $OPENAI_API_KEY
OpenAI-Organization: $ORGANIZATION_ID   # org-...
OpenAI-Project: $PROJECT_ID             # proj_...
```

- The SDK reads `OPENAI_ORG_ID` / `OPENAI_PROJECT_ID` and emits the headers only when set (`Omit()` otherwise).
- New in the 3.x client: `admin_api_key` from **`OPENAI_ADMIN_KEY`** (sent as the bearer for admin calls), `webhook_secret` from `OPENAI_WEBHOOK_SECRET`, and a `workload_identity=` option (OIDC or X.509) that replaces a static key — the client then uses the placeholder key `workload-identity-auth`.
- Headers mainly matter for multi-org users or legacy user keys; a project/service-account key already implies its project. *(Web-verified 2026-07-12.)* Mismatched `OpenAI-Organization` → 401 *(community reports; unverified at source)*.

## Best practices (never in code, rotate, scope)
*(Web-verified 2026-07-12; not re-fetched.)*
- **Never hardcode keys**; load from env / a secret manager.
- **Rotate** periodically and on suspected exposure. The spec now supports `expires_in_seconds` on keys — use expiring keys where possible.
- **Scope narrowly** — one project/service account per workload, restricted or read-only scopes, plus a per-key `spend_limit`.
- **Prefer keyless** workload identity (OIDC federation) for CI/cloud workloads where available *(inferred from the new endpoints; no OpenAI best-practice text seen)*.
- **Separate projects** for prod vs dev.

## Relevance to this repo (OPENAI_API_KEY server-side only; RELAY_KEY is separate client-facing auth; keys in Render env, sync:false)
- `render.yaml` declares **`OPENAI_API_KEY`** with `sync: false` — injected via the Render dashboard, never committed. It should be a service-account key with restricted scopes, an expiry, and a spend limit.
- **`RELAY_KEY`** (`sync: false`) is a separate client-facing secret gating the relay (`RELAY_AUTH_ENABLED: true`); the upstream key is never exposed to relay clients.
- `OPENAI_ORG_ID` / `OPENAI_PROJECT_ID` are not set; fine with a project-scoped key.
- The relay forwards with `httpx`, not the SDK client, so SDK-only features (`workload_identity`, `admin_api_key`) do not apply without code changes. `/v1/proxy` blocks `/v1/admin` and `/v1/webhooks`; `/v1/organization/*` is not on the blocklist — check whether that is intended (admin endpoints need an admin key the relay does not hold).
- `CHATGPT_ACTIONS_SECRET` is a third `sync: false` secret, unrelated to OpenAI auth.

## Verify / TODO
- Confirm the dashboard labels (All / Restricted / Read Only) still map to the scope identifiers the spec describes.
- Confirm whether workload identity federation is GA and which issuers are supported (spec only shows `type: oidc`; SDK also has X.509).
- `external_keys` purpose (encryption-at-rest via customer KMS) is inferred from field names (`kms_arn`); confirm in docs.
- Re-check production-best-practices wording once platform.openai.com is reachable.
