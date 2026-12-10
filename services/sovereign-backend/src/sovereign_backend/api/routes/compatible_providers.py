"""
Narrowly typed API endpoints for OpenAI-compatible external providers — Step 42.
Never accepts custom headers, custom paths, raw bodies, or returns credentials/IPs.
"""
from __future__ import annotations
from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.providers.compatible.service import CompatibleProviderService
from sovereign_backend.providers.models import ProviderError

__all__ = ["compatible_providers_router"]
compatible_providers_router = APIRouter()


class CompatibleProviderCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=120)
    base_url: str = Field(min_length=8, max_length=255)


class CompatibleProviderUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    base_url: Optional[str] = Field(default=None, min_length=8, max_length=255)
    enabled: Optional[bool] = None
    expected_revision: Optional[int] = None


class CompatibleProviderCredentialRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    credential: Optional[str] = Field(default=None, max_length=4096)


class CompatibleModelAllowlistRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled_model_ids: list[str] = Field(max_length=500)


def _get_service(request: Request) -> CompatibleProviderService:
    svc = getattr(request.app.state, "compatible_provider_service", None)
    if svc is not None:
        return svc
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope("database_unavailable", "Database not available.", request_id=req_id).model_dump(),
        )
    svc = CompatibleProviderService(db._config.db_path, busy_timeout_ms=db._config.busy_timeout_ms)
    request.app.state.compatible_provider_service = svc
    return svc


def _serialize_compatible(rec) -> dict:
    d = asdict(rec)
    d["allowlist"] = [asdict(a) for a in rec.allowlist]
    return d


@compatible_providers_router.get("/api/v1/compatible-providers")
async def list_compatible_providers(
    request: Request,
    include_archived: bool = Query(default=False),
    _auth: AuthenticatedClient = Depends(require_auth),
):
    svc = _get_service(request)
    items = svc.list_providers(include_archived=include_archived)
    return {"compatible_providers": [_serialize_compatible(i) for i in items]}


@compatible_providers_router.post("/api/v1/compatible-providers")
async def create_compatible_provider(
    body: CompatibleProviderCreateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        rec = svc.create_provider(display_name=body.display_name, base_url=body.base_url)
    except ProviderError as err:
        raise HTTPException(
            status_code=400,
            detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump(),
        )
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.get("/api/v1/compatible-providers/{compatible_provider_id}")
async def get_compatible_provider(
    compatible_provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    rec = svc.get_provider(compatible_provider_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.patch("/api/v1/compatible-providers/{compatible_provider_id}")
async def update_compatible_provider(
    compatible_provider_id: str,
    body: CompatibleProviderUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        rec = svc.update_provider(
            compatible_provider_id,
            display_name=body.display_name,
            base_url=body.base_url,
            enabled=body.enabled,
            expected_revision=body.expected_revision,
        )
    except ProviderError as err:
        raise HTTPException(status_code=400, detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=make_error_envelope("revision_conflict", str(exc), request_id=req_id).model_dump())
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.post("/api/v1/compatible-providers/{compatible_provider_id}/archive")
async def archive_compatible_provider(
    compatible_provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    rec = svc.archive_provider(compatible_provider_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.post("/api/v1/compatible-providers/{compatible_provider_id}/restore")
async def restore_compatible_provider(
    compatible_provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    rec = svc.restore_provider(compatible_provider_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.post("/api/v1/compatible-providers/{compatible_provider_id}/credential")
async def set_compatible_provider_credential(
    compatible_provider_id: str,
    body: CompatibleProviderCredentialRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        rec = svc.set_credential(compatible_provider_id, body.credential)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=make_error_envelope("invalid_credential", str(exc), request_id=req_id).model_dump())
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.post("/api/v1/compatible-providers/{compatible_provider_id}/test")
async def test_compatible_provider(
    compatible_provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        rec = svc.test_connection(compatible_provider_id)
    except ProviderError as err:
        raise HTTPException(status_code=502, detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}


@compatible_providers_router.post("/api/v1/compatible-providers/{compatible_provider_id}/models/refresh")
async def refresh_compatible_models(
    compatible_provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        models = svc.refresh_models(compatible_provider_id)
    except ProviderError as err:
        raise HTTPException(status_code=502, detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump())
    return {"models": [asdict(m) for m in models]}


@compatible_providers_router.put("/api/v1/compatible-providers/{compatible_provider_id}/allowlist")
async def set_compatible_model_allowlist(
    compatible_provider_id: str,
    body: CompatibleModelAllowlistRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    try:
        rec = svc.set_model_allowlist(compatible_provider_id, body.enabled_model_ids)
    except ProviderError as err:
        raise HTTPException(status_code=400, detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump())
    if rec is None:
        raise HTTPException(status_code=404, detail=make_error_envelope("not_found", "Compatible provider not found.", request_id=req_id).model_dump())
    return {"compatible_provider": _serialize_compatible(rec)}
