---
source_id: oa_docs_realtime
title: Realtime
category: openai_docs
source_urls:
  - https://platform.openai.com/docs/guides/realtime
  - https://developers.openai.com/api/docs/guides/realtime-websocket
  - https://developers.openai.com/api/docs/guides/realtime-webrtc
  - https://developers.openai.com/api/docs/guides/voice-sip
  - https://developers.openai.com/api/docs/guides/live-prompting
  - https://developers.openai.com/api/docs/models/gpt-live-1.1
  - https://developers.openai.com/api/reference/resources/live/methods/create
  - https://openai.com/index/introducing-gpt-live-1-in-the-api/
  - https://openai.com/index/introducing-gpt-realtime/
  - https://github.com/openai/openai-openapi
  - https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml
fetched: 2026-12-21
fetch_method: Parsed openai-openapi openapi.yaml (master @21ddab3, info.version 2.3.0) with python-yaml — /realtime/* and new /live/* operations, Live* schemas, ModelIdsLive, realtime model enums + x-openai-enum-deprecations, event-type strings, webhook names — diffed against the July baseline (a327690). GPT-Live launch date, pricing and Live-vs-Realtime positioning web-searched (developers.openai.com / openai.com blocked to automated fetch). Relay facts read from the working tree (git log, app/api/tools_api.py). · 2026-12-21 — re-diffed openai-openapi @84a02f9 against @21ddab3 (python-yaml, schema/field level)
pull_status: fetched
verify: curl -sS https://raw.githubusercontent.com/openai/openai-openapi/master/openapi.yaml | grep -nE '^  /(realtime|live)/|gpt-live-1|gpt-realtime-2\.1'
---

# Realtime (and Live)

> Provenance: Paths, schemas, model enums, shutdown dates and event names come from the openai-openapi spec (@21ddab3) fetched 2026-12-08. GPT-Live launch timing, pricing and the "Live vs Realtime" framing are web-searched (secondary/doc-snippet sources) and flagged where used. The July version's relay section described `app/routes/realtime.py`, which no longer exists.

> **Update 2026-12-21 (spec @84a02f9):** new Live model **`gpt-live-1.2`** (now the spec's Live session example). **`gpt-live-1`** and **`gpt-realtime-2`** have an announced shutdown of **2027-06-01**. `gpt-realtime-2025-08-25` is gone from the spec. The relay still has no realtime or live routes, by design.

## What it is
The **Realtime API** is OpenAI's low-latency, event-driven interface for speech-to-speech (and speech-to-text) with a realtime model: open a persistent connection, stream audio/text up, receive audio/text/transcript deltas back. Since July a second voice API exists alongside it — the **Live API** (`/live/sessions`, models `gpt-live-1` / `gpt-live-1.1`) — which separates the voice front-end from task execution via **delegation** (see below). Realtime is **not** deprecated: all nine `/realtime/*` paths remain, none marked `deprecated`.

## Transports & sessions (Realtime)
- **WebRTC** — browser/client audio; auth with a short-lived client secret from `POST /realtime/client_secrets`. `POST /realtime/calls` creates a WebRTC call and returns the SDP answer.
- **WebSocket** — server-to-server; you manage the input audio buffer (base64 audio as JSON events).
- **SIP** — inbound phone calls: `/realtime/calls/{call_id}/accept|hangup|refer|reject` + the `realtime.call.incoming` webhook. Per the voice-SIP guide (web search), **outbound** SIP calling is a Live API feature, not Realtime.

Realtime paths in the spec (unchanged set since July): `/realtime/calls`, `/realtime/calls/{call_id}/{accept,hangup,refer,reject}`, `/realtime/client_secrets`, `/realtime/sessions`, `/realtime/transcription_sessions`, `/realtime/translations/client_secrets`.

## Live API (new since July — `/live/sessions`)
From the spec (tag `Live`):

| Endpoint | What it does |
|---|---|
| `POST /live/sessions` | Create a session: `transport.type: webrtc` + SDP offer → 201 with SDP answer; or `transport.type: sip` + E.164 `destination` + per-call trunk credentials → **places an outbound call** (201 does not mean answered). Ringing capped at 3 min, connected calls at 2 h. Retry with care — a retry can place a second call. |
| `POST /live/sessions/{id}/accept` | Accept an **incoming** SIP call (session type `live`, model, startup config). |
| `POST /live/sessions/{id}/reject` · `/refer` · `/hangup` | Reject, transfer ("Transfer call"), or hang up. |
| `POST /live/sessions/{id}/fork` | Fork a **stored** session onto a new WebRTC connection. |
| `GET /live/sessions/{id}/content` | Download a stored session recording — stereo WAV, input audio left / output audio right. Requires the session to have started with `store: true` (default `false`). |

- Session ids are opaque `live_…`. Call progress is monitored over a **sideband WebSocket** attached to the session id (`/v1/live/sessions/{id}/attach`, named in the spec's `x-oaiMeta`; not a REST path). Inbound calls arrive via the `live.call.incoming` webhook.
- Session config (`LiveSessionCreateParams`): `model`, `instructions` (frontend), `input` (≤128 text messages of history), `audio`, `delegation`, `triggers`, `store`, `client`, `safety_identifier`; media sessions add `wake_policy` and `idle_timeout_s`.
- **Delegation**: omitted/`client` → your backend handles delegated tasks from delegation events; `responses` → a Responses model (own instructions + tools) runs them; `decisions` → the Decisions API. This is the structural difference from Realtime, where the voice model itself is the agent (third-party comparison; consistent with the schema).
- Event names are `session.*` / `transport.*` / `decision.*` (e.g. `session.start`, `session.update`, `session.output_audio.delta`, `session.input_transcript.delta`, `session.delegation.created`, `transport.ringing`, `transport.answered`, `transport.dtmf.received`) — **not** the Realtime event names.
- Web-searched (verify): GPT-Live-1 API launch post dated 2026-09-10; GPT-Live-1.1 billed per minute (~$0.05 active, ~$0.02 standby) with backend model/tool usage billed separately; Live models only available via the Live sessions endpoint.

## Current model names (spec @21ddab3, 2026-12-08)
- Realtime session `model` enum now includes **`gpt-realtime-2.1`** and **`gpt-realtime-2.1-mini`** (absent from the July spec; July's mention was web-only), plus `gpt-realtime`, `gpt-realtime-1.5`, `gpt-realtime-2`, `gpt-realtime-mini(-2025-10-06/-2025-12-15)`, legacy `gpt-4o(-mini)-realtime-preview*`, and `gpt-audio-1.5` / `gpt-audio-mini*`. Spec examples now use `gpt-realtime-2.1`.
- **Shutdowns**: `gpt-realtime-2025-08-28`, `gpt-realtime-mini-2025-12-15`, `gpt-audio-mini-2025-12-15` → **2027-01-20**. The Speech API's `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts*` shut down **2027-01-06**; the spec says to migrate to `gpt-realtime-2.1-mini` via Realtime.
- Live: `gpt-live-1`, `gpt-live-1.1` (example). Transcription enum adds `gpt-live-transcribe` and `gpt-transcribe`.
- Net: `gpt-realtime-2.1` is the spec's default example; `gpt-realtime` remains a valid alias.

## Key events (Realtime)
Still present in the spec: `session.update` / `session.created`, `input_audio_buffer.append|commit|clear`, `conversation.item.create`, `response.create`, `response.done`, `response.output_audio.delta` (legacy `response.audio.delta`), transcript/text deltas. Full-duplex: the server streams deltas while the client can append audio or interrupt at any time.

## Relevance to this repo (Realtime removed from the relay)
- The relay **no longer serves Realtime**. `app/routes/realtime.py` (the `/v1/realtime/ws` WebSocket proxy) was deleted in commit `2a3a85e` ("Remove the realtime surface…"), and the `websockets` dependency went with it. `app/api/tools_api.py` records why: `POST /v1/realtime/sessions` returned 404 upstream, and the supported shape is browser → OpenAI over WebRTC with a `/realtime/client_secrets` token. AGENTS.md says do not re-add without checking why it went.
- The July notes about `additional_headers`, `ALLOWED_REALTIME_MODELS` and the `config.py` `REALTIME_MODEL` default are obsolete — that code is gone (`app/core/config.py` no longer reads `REALTIME_MODEL`).
- The unused `OPENAI_REALTIME_BETA` / `REALTIME_MODEL` lines were removed from `.env.example.env` on 2026-12-08.
- Live is not proxied either; like Realtime it is a browser/telephony-direct pattern, and `/live/sessions/{id}/content` would hit the relay proxy's `*/content` block.

## Verify / TODO
- [ ] Confirm GPT-Live pricing, GA status and launch dates on the live models/pricing pages (web-search only).
- [ ] Confirm whether new voice work should target Live or Realtime — the spec keeps both active.
- [x] Drop the stale `OPENAI_REALTIME_BETA` / `REALTIME_MODEL` lines from `.env.example.env` (done 2026-12-08).
