"""
Model registry endpoints — Step 28.
GET/POST /api/v1/registry/models
GET/PATCH /api/v1/registry/models/{model_id}
POST /api/v1/registry/models/{model_id}/archive|restore|refresh
Authentication required. No path in responses.
"""
from __future__ import annotations
import json
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.registry.models.models import (
    ModelCreateRequest, ModelUpdateRequest, ModelResponse, ModelListResponse,
)

__all__ = ["registry_models_router"]
registry_models_router = APIRouter()
_ERR_DB = "database_unavailable"
_ERR_CONFLICT = "model_revision_conflict"
_ERR_NOT_FOUND = "model_not_found"


def _svc(request: Request):
    svc = getattr(request.app.state, "model_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail=make_error_envelope(_ERR_DB, "Model service unavailable.", request_id=getattr(request.state, "request_id", None)).model_dump())
    return svc


def _req_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


@registry_models_router.get("/api/v1/registry/models", response_model=ModelListResponse)
async def list_models(
    request: Request, _auth: AuthenticatedClient = Depends(require_auth),
    project_id: str = Query(...),
    status: str | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=100),
) -> ModelListResponse:
    return await _svc(request).list_models(project_id=project_id, status=status, query=q, limit=limit)


@registry_models_router.post("/api/v1/registry/models", status_code=201, response_model=ModelResponse)
async def create_model(body: ModelCreateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    response, err = await _svc(request).create_model(body)
    if err:
        raise HTTPException(status_code=422, detail=make_error_envelope(err, err.replace("_", " "), request_id=_req_id(request)).model_dump())
    return response


@registry_models_router.get("/api/v1/registry/models/{model_id}", response_model=ModelResponse)
async def get_model(model_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    result = await _svc(request).get_model(model_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NOT_FOUND, "Model not found.", request_id=_req_id(request)).model_dump())
    return result


@registry_models_router.patch("/api/v1/registry/models/{model_id}", response_model=ModelResponse)
async def update_model(model_id: str, body: ModelUpdateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    response, conflict = await _svc(request).update_model(model_id, body)
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Model revision conflict.", request_id=_req_id(request)).model_dump())
    return response


async def _parse_revision(request: Request) -> int:
    try:
        data = json.loads(await request.body())
        return int(data.get("expected_revision", 0))
    except Exception:
        raise HTTPException(status_code=422, detail=make_error_envelope("validation_failed", "expected_revision required.", request_id=_req_id(request)).model_dump())


@registry_models_router.post("/api/v1/registry/models/{model_id}/archive", response_model=ModelResponse)
async def archive_model(model_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    rev = await _parse_revision(request)
    response, conflict = await _svc(request).archive_model(model_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NOT_FOUND, "Model not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Model revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_models_router.post("/api/v1/registry/models/{model_id}/restore", response_model=ModelResponse)
async def restore_model(model_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    rev = await _parse_revision(request)
    response, conflict = await _svc(request).restore_model(model_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NOT_FOUND, "Model not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Model revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_models_router.post("/api/v1/registry/models/{model_id}/refresh", response_model=ModelResponse)
async def refresh_model(model_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ModelResponse:
    result = await _svc(request).refresh_model(model_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NOT_FOUND, "Model not found.", request_id=_req_id(request)).model_dump())
    return result
