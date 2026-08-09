"""Artifact registry endpoints — Step 28."""
from __future__ import annotations
import json
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.registry.artifacts.models import (
    ArtifactCreateRequest, ArtifactUpdateRequest, ArtifactResponse, ArtifactListResponse,
)

__all__ = ["registry_artifacts_router"]
registry_artifacts_router = APIRouter()
_ERR_DB = "database_unavailable"
_ERR_CONFLICT = "artifact_revision_conflict"
_ERR_NF = "artifact_not_found"


def _svc(request: Request):
    svc = getattr(request.app.state, "artifact_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail=make_error_envelope(_ERR_DB, "Artifact service unavailable.", request_id=getattr(request.state, "request_id", None)).model_dump())
    return svc


def _req_id(request: Request): return getattr(request.state, "request_id", None)


async def _rev(request: Request) -> int:
    try:
        return int(json.loads(await request.body()).get("expected_revision", 0))
    except Exception:
        raise HTTPException(status_code=422, detail=make_error_envelope("validation_failed", "expected_revision required.", request_id=_req_id(request)).model_dump())


@registry_artifacts_router.get("/api/v1/registry/artifacts", response_model=ArtifactListResponse)
async def list_artifacts(request: Request, _auth: AuthenticatedClient = Depends(require_auth), project_id: str = Query(...), status: str | None = Query(default=None), q: str | None = Query(default=None, max_length=120), limit: int = Query(default=50, ge=1, le=100)) -> ArtifactListResponse:
    return await _svc(request).list_artifacts(project_id=project_id, status=status, query=q, limit=limit)


@registry_artifacts_router.post("/api/v1/registry/artifacts", status_code=201, response_model=ArtifactResponse)
async def create_artifact(body: ArtifactCreateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    response, err = await _svc(request).create_artifact(body)
    if err:
        raise HTTPException(status_code=422, detail=make_error_envelope(err, err, request_id=_req_id(request)).model_dump())
    return response


@registry_artifacts_router.get("/api/v1/registry/artifacts/{artifact_id}", response_model=ArtifactResponse)
async def get_artifact(artifact_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    result = await _svc(request).get_artifact(artifact_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Artifact not found.", request_id=_req_id(request)).model_dump())
    return result


@registry_artifacts_router.patch("/api/v1/registry/artifacts/{artifact_id}", response_model=ArtifactResponse)
async def update_artifact(artifact_id: str, body: ArtifactUpdateRequest, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    response, conflict = await _svc(request).update_artifact(artifact_id, body)
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Artifact revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_artifacts_router.post("/api/v1/registry/artifacts/{artifact_id}/archive", response_model=ArtifactResponse)
async def archive_artifact(artifact_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    rev = await _rev(request)
    response, conflict = await _svc(request).archive_artifact(artifact_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Artifact not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_artifacts_router.post("/api/v1/registry/artifacts/{artifact_id}/restore", response_model=ArtifactResponse)
async def restore_artifact(artifact_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    rev = await _rev(request)
    response, conflict = await _svc(request).restore_artifact(artifact_id, rev)
    if response is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Artifact not found.", request_id=_req_id(request)).model_dump())
    if conflict:
        raise HTTPException(status_code=409, detail=make_error_envelope(_ERR_CONFLICT, "Revision conflict.", request_id=_req_id(request)).model_dump())
    return response


@registry_artifacts_router.post("/api/v1/registry/artifacts/{artifact_id}/refresh", response_model=ArtifactResponse)
async def refresh_artifact(artifact_id: str, request: Request, _auth: AuthenticatedClient = Depends(require_auth)) -> ArtifactResponse:
    result = await _svc(request).refresh_artifact(artifact_id)
    if result is None:
        raise HTTPException(status_code=404, detail=make_error_envelope(_ERR_NF, "Artifact not found.", request_id=_req_id(request)).model_dump())
    return result
