"""Model inventory from the configured upstream, not a production stub."""
from __future__ import annotations

import os
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, Response

from app.api.forward_openai import forward_openai_method_path
from app.core.config import settings

router = APIRouter(prefix="/v1/models", tags=["models"])
_MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,255}")


def _test_fixture_enabled() -> bool:
    # The offline CI socket tests deliberately have no OpenAI credentials.
    # Never use a fabricated model inventory in normal development or production.
    return (
        os.getenv("RELAY_MODELS_TEST_FIXTURE") == "1"
        and settings.APP_MODE == "test"
        and settings.ENVIRONMENT == "test"
        and settings.OPENAI_API_KEY in ("", "dummy-tests-api-key")
    )


@router.get("")
async def list_models() -> Response:
    if _test_fixture_enabled():
        return JSONResponse({
            "object": "list", "source": "test_fixture",
            "data": [{"object": "model", "id": settings.DEFAULT_MODEL, "owned_by": "test_fixture"}],
        })
    # Deliberately use the configured project/key, not client-supplied headers.
    return await forward_openai_method_path("GET", "/v1/models")


@router.get("/{model_id}")
async def retrieve_model(model_id: str) -> Response:
    if not _MODEL_ID.fullmatch(model_id):
        raise HTTPException(status_code=400, detail="Invalid model ID")
    if _test_fixture_enabled():
        return JSONResponse({"object": "model", "id": model_id, "owned_by": "test_fixture", "source": "test_fixture"})
    return await forward_openai_method_path("GET", f"/v1/models/{model_id}")
