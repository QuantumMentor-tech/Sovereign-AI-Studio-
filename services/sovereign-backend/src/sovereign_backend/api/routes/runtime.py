"""
Runtime adapter API endpoints — Step 33.
All endpoints require authentication.
No executable paths, flags, or environment from renderer.
"""
from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.runtime.limits import MAX_PROMPT_CHARS, MAX_NEW_TOKENS
from sovereign_backend.runtime.models import (
    AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
    GenerateOnceRequest, GenerateOnceResult, RuntimeStatus,
)

__all__ = ["runtime_router"]
runtime_router = APIRouter()

_ERR_RUNTIME = "runtime_service_unavailable"
_ERR_DB = "database_unavailable"


def _get_coordinator(request: Request):
    coord = getattr(request.app.state, "runtime_coordinator", None)
    if coord is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(
                _ERR_RUNTIME, "Runtime service not available.", request_id=req_id,
            ).model_dump(),
        )
    return coord


# ── List adapters ─────────────────────────────────────────────────────────────

@runtime_router.get("/api/v1/runtime/adapters", response_model=list[AdapterInfo])
async def list_adapters(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[AdapterInfo]:
    """List all registered runtime adapters. No executable paths returned."""
    coord = _get_coordinator(request)
    return coord.list_adapters()


# ── Probe adapters ────────────────────────────────────────────────────────────

@runtime_router.post("/api/v1/runtime/adapters/probe", response_model=list[AdapterProbeResult])
async def probe_adapters(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[AdapterProbeResult]:
    """Probe all runtime adapters for availability. No options accepted from renderer."""
    import asyncio
    coord = _get_coordinator(request)
    results = await asyncio.to_thread(coord.probe_all)
    return results


# ── Model compatibility ───────────────────────────────────────────────────────

class CompatibilityQuery(BaseModel):
    adapter_id: Optional[str] = None


@runtime_router.get(
    "/api/v1/runtime/models/{model_id}/compatibility",
    response_model=list[ModelCompatibilityResult],
)
async def get_compatibility(
    request: Request,
    model_id: str,
    adapter_id: Optional[str] = None,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[ModelCompatibilityResult]:
    """Get model-adapter compatibility. Never returns model path."""
    coord = _get_coordinator(request)
    # Get hardware snapshot from hardware service if available
    hw_snapshot = None
    hw_svc = getattr(request.app.state, "hardware_service", None)
    if hw_svc is not None:
        try:
            cached = hw_svc._cache.get()
            if cached:
                hw_snapshot = cached.model_dump()
        except Exception:
            pass

    import asyncio
    results = await asyncio.to_thread(
        coord.resolve_compatibility, model_id, adapter_id, hw_snapshot
    )
    return results


# ── Prepare ───────────────────────────────────────────────────────────────────

class PrepareRequest(BaseModel):
    adapter_id: str


@runtime_router.post("/api/v1/runtime/models/{model_id}/prepare")
async def prepare_model(
    request: Request,
    model_id: str,
    body: PrepareRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Resolve compatibility and prepare for execution."""
    coord = _get_coordinator(request)
    results = coord.resolve_compatibility(model_id, body.adapter_id)
    if not results:
        raise HTTPException(status_code=404, detail={"error": "No compatibility result"})
    r = results[0]
    return {
        "model_id": model_id,
        "adapter_id": body.adapter_id,
        "compatibility_state": r.compatibility_state,
        "preferred_compute_hint": r.preferred_compute_hint,
        "warnings": r.warnings,
    }


# ── Generate once ─────────────────────────────────────────────────────────────

class GenerateBody(BaseModel):
    model_id: str
    adapter_id: str
    prompt: str
    maximum_new_tokens: int = 32
    temperature: float = 0.7
    seed: Optional[int] = None


@runtime_router.post("/api/v1/runtime/models/{model_id}/generate-once",
                     response_model=GenerateOnceResult)
async def generate_once_endpoint(
    request: Request,
    model_id: str,
    body: GenerateBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerateOnceResult:
    """
    Submit a one-shot inference request through the job system.
    Prompt not persisted or returned. No raw command in response.
    """
    import asyncio
    import uuid

    coord = _get_coordinator(request)
    db = getattr(request.app.state, "db_manager", None)

    # Validate limits
    if len(body.prompt) > MAX_PROMPT_CHARS:
        raise HTTPException(status_code=422, detail={"error": "Prompt too long"})
    if body.maximum_new_tokens > MAX_NEW_TOKENS:
        raise HTTPException(status_code=422, detail={"error": "maximum_new_tokens exceeds limit"})

    gen_request = GenerateOnceRequest(
        model_id=model_id,
        prompt=body.prompt,
        maximum_new_tokens=body.maximum_new_tokens,
        temperature=body.temperature,
        seed=body.seed,
    )

    job_id = str(uuid.uuid4())
    result = await asyncio.to_thread(
        coord.generate_once_sync,
        job_id, gen_request, body.adapter_id, None,
    )
    return result


# ── Stop ─────────────────────────────────────────────────────────────────────

@runtime_router.post("/api/v1/runtime/stop")
async def stop_runtime(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Stop current runtime execution. Does not stop the backend."""
    coord = _get_coordinator(request)
    had_active = coord.stop_current()
    return {"stopped": had_active}


# ── Status ────────────────────────────────────────────────────────────────────

@runtime_router.get("/api/v1/runtime/status", response_model=RuntimeStatus)
async def get_runtime_status(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> RuntimeStatus:
    coord = _get_coordinator(request)
    return coord.get_status()
