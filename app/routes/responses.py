from __future__ import annotations

import json

from fastapi import APIRouter, Request

from app.api.action_schemas import RESPONSES_BODY, RESPONSES_COMPACT_BODY
from app.api.forward_openai import forward_openai_method_path, forward_openai_request
from app.core.config import get_settings

router = APIRouter(prefix="/v1", tags=["responses"])

_SETTINGS = get_settings()

@router.post("/responses", openapi_extra=RESPONSES_BODY)
async def create_response(request: Request):
    """
    POST /v1/responses
    - Parses JSON body.
    - Injects tools manifest if caller omitted tools and injection is enabled.
    - Passes through to upstream for non-JSON bodies.
    """
    raw = await request.body()
    if not raw:
        return await forward_openai_request(request)
    try:
        body = json.loads(raw.decode("utf-8"))
    except Exception:
        return await forward_openai_request(request)
    if isinstance(body, dict):
        return await forward_openai_method_path(
            "POST",
            "/v1/responses",
            json_body=body,
            inbound_headers=request.headers,
            request=request,
        )
    return await forward_openai_request(request)

@router.post("/responses/input_tokens")
async def responses_input_tokens(request: Request):
    """Canonical alias for the Responses input-token count endpoint."""
    return await forward_openai_request(request)

@router.get("/responses/{response_id}")
async def retrieve_response(response_id: str, request: Request):
    """
    GET /v1/responses/{response_id}
    Pure passthrough; required to prevent FastAPI 404 in the relay.
    """
    return await forward_openai_request(request)

@router.post("/responses/{response_id}/cancel")
async def cancel_response(response_id: str, request: Request):
    """POST /v1/responses/{response_id}/cancel (Passthrough)."""
    return await forward_openai_request(request)

@router.get("/responses/{response_id}/input_items")
async def response_input_items(response_id: str, request: Request):
    """GET /v1/responses/{response_id}/input_items (Passthrough)."""
    return await forward_openai_request(request)

@router.post("/responses/compact", openapi_extra=RESPONSES_COMPACT_BODY)
async def responses_compact(request: Request):
    """
    POST /v1/responses/compact -- pass-through to OpenAI's compact endpoint.

    This used to be a local adapter: it rebuilt the body as a plain
    POST /v1/responses call and relabelled the reply `response.compaction`. That
    never compacted anything -- callers got an ordinary model reply with no
    compaction item or `encrypted_content`, and `previous_response_id`,
    `prompt_cache_*`, `service_tier` and `safety_identifier` were dropped.

    Now the body is forwarded unchanged. The one relay addition: upstream
    requires `model`, so DEFAULT_MODEL fills it when the caller omits it.
    """
    raw = await request.body()
    try:
        body = json.loads(raw.decode("utf-8")) if raw else {}
    except Exception:
        return await forward_openai_request(request)
    if not isinstance(body, dict):
        return await forward_openai_request(request)
    if not body.get("model"):
        body["model"] = get_settings().DEFAULT_MODEL
    return await forward_openai_method_path(
        "POST",
        "/v1/responses/compact",
        json_body=body,
        inbound_headers=request.headers,
        request=request,
    )
