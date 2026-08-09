"""Dataset registry endpoints — Step 28."""
from __future__ import annotations
import json
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.registry.datasets.models import (
    DatasetCreateRequest, DatasetUpdateRequest, DatasetResponse, DatasetListResponse,
)

__all__ = ["registry_datasets_router"]
registry_datasets_router = APIRouter()
_ERR_DB = "database_unavailable"
_ERR_CONFLICT = "dataset_revision_conflict"
_ERR_NF = "dataset_not_found"


def _svc(request: Request):
    svc = getattr(request.app.state, "dataset_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail=make_error_envelope(_ERR_DB, "Dataset service unavailable.", request_id=getattr(request.state, "request_id", None)).model_dump())
    return svc


def _req_id(request: Request): return getattr(request.state, "request_id", None)


async def _rev(request: Request) -> int:
    try:
        return int(json.loads(await request.body()).get("expected_revision", 0))
    except Exception:
        raise HTTPException(status_code=422, detail=make_error_envelope("validation_failed", "expected_revision required.", request_id=_req_id(request)).model_dump())


@registry_datasets_router.get("/api/v1/registry/datasets", response_model=DatasetListResponse)
async def list_datasets(request: Request, _auth: AuthenticatedClient = Depends(require_auth), project_id: str = Query(...), status: str | None = Query(default=None), q: str | None = Query(default=None, max_length=120), limit: int = Query(default=50, ge=1, le=100)) -> DatasetListResponse:
    return await _svc(request).list_datasets(project_id=project_id, status=status, query=q, limit=limit)


@registry_datasets_router.post("/api/v1/registry/datasets", status_code=201, response_model=DatasetResponse)
async def create_dataset(body: DatasetCreateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    response, err = await _svc(request).create_dataset(body)
    if err:
        raise HTTPException(status_code=422, detail=make_error_envelope(err, err, request_id=_req_id(request)).model_dump())
    return response


@registry_datasets_router.get("/api/v1/registry/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(dataset_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    result = await _svc(request).get_dataset(dataset_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Dataset not found.", request_id=_req_id(request)).model_dump())
    return result


@registry_datasets_router.patch("/api/v1/registry/datasets/{dataset_id}", response_model=DatasetResponse)
async def update_dataset(dataset_id: str, body: DatasetUpdateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    response, conflict = await _svc(request).update_dataset(dataset_id, body)
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Dataset revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_datasets_router.post("/api/v1/registry/datasets/{dataset_id}/archive", response_model=DatasetResponse)
async def archive_dataset(dataset_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    rev = await _rev(request)
    response, conflict = await _svc(request).archive_dataset(dataset_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Dataset not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_datasets_router.post("/api/v1/registry/datasets/{dataset_id}/restore", response_model=DatasetResponse)
async def restore_dataset(dataset_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    rev = await _rev(request)
    response, conflict = await _svc(request).restore_dataset(dataset_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Dataset not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_datasets_router.post("/api/v1/registry/datasets/{dataset_id}/refresh", response_model=DatasetResponse)
async def refresh_dataset(dataset_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> DatasetResponse:
    result = await _svc(request).refresh_dataset(dataset_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Dataset not found.", request_id=_req_id(request)).model_dump())
    return result
