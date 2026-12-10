"""
Generation preset API endpoints — Step 35.
All endpoints require authentication. Never mutates presets during compatibility checks.
"""
from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.generation_presets.models import (
    GenerationPresetCreate,
    GenerationPresetListResponse,
    GenerationPresetResponse,
    GenerationPresetRevisionAction,
    GenerationPresetUpdate,
    PresetCompatibilityRequest,
    PresetCompatibilityResult,
)
from sovereign_backend.generation_presets.service import GenerationPresetService

__all__ = ["generation_presets_router"]
generation_presets_router = APIRouter()


def _require_db(request: Request):
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope("database_unavailable", "Database not available.", request_id=req_id).model_dump(),
        )
    return db


def _get_svc(request: Request) -> GenerationPresetService:
    db = _require_db(request)
    return GenerationPresetService(db._config.db_path, db._config.busy_timeout_ms)


def _raise_domain_error(exc: ValueError) -> None:
    msg = str(exc)
    if "not found" in msg.lower():
        raise HTTPException(status_code=404, detail={"error": msg}) from exc
    if "revision conflict" in msg.lower():
        raise HTTPException(status_code=409, detail={"error": msg}) from exc
    raise HTTPException(status_code=422, detail={"error": msg}) from exc


@generation_presets_router.get("/api/v1/generation-presets", response_model=GenerationPresetListResponse)
async def list_generation_presets(
    request: Request,
    project_id: Optional[str] = Query(default=None),
    workspace_id: Optional[str] = Query(default=None),
    include_archived: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetListResponse:
    return _get_svc(request).list_presets(
        project_id=project_id,
        workspace_id=workspace_id,
        include_archived=include_archived,
        limit=limit,
    )


@generation_presets_router.post("/api/v1/generation-presets", response_model=GenerationPresetResponse, status_code=201)
async def create_generation_preset(
    request: Request,
    body: GenerationPresetCreate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetResponse:
    try:
        return _get_svc(request).create_preset(body)
    except ValueError as exc:
        _raise_domain_error(exc)


@generation_presets_router.get("/api/v1/generation-presets/{preset_id}", response_model=GenerationPresetResponse)
async def get_generation_preset(
    request: Request,
    preset_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetResponse:
    preset = _get_svc(request).get_preset(preset_id)
    if preset is None:
        raise HTTPException(status_code=404, detail={"error": "Generation preset not found"})
    return preset


@generation_presets_router.patch("/api/v1/generation-presets/{preset_id}", response_model=GenerationPresetResponse)
async def update_generation_preset(
    request: Request,
    preset_id: str,
    body: GenerationPresetUpdate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetResponse:
    try:
        preset = _get_svc(request).update_preset(preset_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)
    if preset is None:
        raise HTTPException(status_code=404, detail={"error": "Generation preset not found"})
    return preset


@generation_presets_router.post("/api/v1/generation-presets/{preset_id}/archive", response_model=GenerationPresetResponse)
async def archive_generation_preset(
    request: Request,
    preset_id: str,
    body: GenerationPresetRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetResponse:
    try:
        preset = _get_svc(request).archive_preset(preset_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if preset is None:
        raise HTTPException(status_code=404, detail={"error": "Generation preset not found"})
    return preset


@generation_presets_router.post("/api/v1/generation-presets/{preset_id}/restore", response_model=GenerationPresetResponse)
async def restore_generation_preset(
    request: Request,
    preset_id: str,
    body: GenerationPresetRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationPresetResponse:
    try:
        preset = _get_svc(request).restore_preset(preset_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if preset is None:
        raise HTTPException(status_code=404, detail={"error": "Generation preset not found"})
    return preset


@generation_presets_router.post("/api/v1/generation-presets/{preset_id}/compatibility", response_model=PresetCompatibilityResult)
async def check_generation_preset_compatibility(
    request: Request,
    preset_id: str,
    body: PresetCompatibilityRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PresetCompatibilityResult:
    result = _get_svc(request).check_compatibility(preset_id, body.runtime_adapter_id)
    if result is None:
        raise HTTPException(status_code=404, detail={"error": "Generation preset not found"})
    return result
