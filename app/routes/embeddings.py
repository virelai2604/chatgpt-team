from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.api.action_schemas import EMBEDDINGS_BODY
from app.api.forward_openai import UpstreamJSONError, forward_embeddings_create

router = APIRouter(prefix="/v1", tags=["embeddings"])


@router.post("/embeddings", openapi_extra=EMBEDDINGS_BODY)
async def create_embedding(request: Request) -> JSONResponse:
    body: Dict[str, Any] = await request.json()
    try:
        resp = await forward_embeddings_create(body)
    except UpstreamJSONError as exc:
        # Before this, upstream 4xx/5xx bodies were returned with HTTP 200.
        return JSONResponse(status_code=exc.status_code, content=exc.payload)
    payload = resp.model_dump() if hasattr(resp, "model_dump") else resp
    return JSONResponse(content=payload)
