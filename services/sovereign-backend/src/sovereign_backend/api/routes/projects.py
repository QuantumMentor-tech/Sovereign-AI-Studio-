"""
Project endpoints — Step 27.
GET    /api/v1/projects
POST   /api/v1/projects
GET    /api/v1/projects/{project_id}
PATCH  /api/v1/projects/{project_id}
POST   /api/v1/projects/{project_id}/archive
POST   /api/v1/projects/{project_id}/restore
Authentication required. No deletion.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.projects.models import (
    ProjectCreateRequest, ProjectUpdateRequest, ProjectResponse, ProjectListResponse,
)

__all__ = ["projects_router"]
projects_router = APIRouter()
_ERR_DB = "database_unavailable"


def _get_svc(request: Request):
    svc = getattr(request.app.state, "project_service", None)
    if svc is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Project service unavailable.", request_id=req_id).model_dump(),
        )
    return svc


def _req_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


@projects_router.get("/api/v1/projects", response_model=ProjectListResponse)
async def list_projects(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
    status: str | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=100),
) -> ProjectListResponse:
    svc = _get_svc(request)
    return await svc.list_projects(status=status, query=q, limit=limit)


@projects_router.post("/api/v1/projects", status_code=201, response_model=ProjectResponse)
async def create_project(
    body: ProjectCreateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProjectResponse:
    svc = _get_svc(request)
    response, err = await svc.create_project(body)
    if err == "project_name_conflict":
        env = make_error_envelope("project_name_conflict", "A project with this name already exists.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@projects_router.get("/api/v1/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProjectResponse:
    svc = _get_svc(request)
    result = await svc.get_project(project_id)
    if result is None:
        env = make_error_envelope("project_not_found", "Project not found.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    return result


@projects_router.patch("/api/v1/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    body: ProjectUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProjectResponse:
    svc = _get_svc(request)
    response, conflict = await svc.update_project(project_id, body)
    if conflict:
        env = make_error_envelope("project_revision_conflict", "Project revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@projects_router.post("/api/v1/projects/{project_id}/archive", response_model=ProjectResponse)
async def archive_project(
    project_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProjectResponse:
    from pydantic import BaseModel
    class ArchiveBody(BaseModel):
        model_config = {"extra": "forbid"}
        expected_revision: int
    import json
    body_bytes = await request.body()
    try:
        data = json.loads(body_bytes)
        body = ArchiveBody(**data)
    except Exception:
        env = make_error_envelope("validation_failed", "expected_revision required.", request_id=_req_id(request))
        raise HTTPException(status_code=422, detail=env.model_dump())
    svc = _get_svc(request)
    response, conflict = await svc.archive_project(project_id, body.expected_revision)
    if response is None:
        env = make_error_envelope("project_not_found", "Project not found.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    if conflict:
        env = make_error_envelope("project_revision_conflict", "Project revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@projects_router.post("/api/v1/projects/{project_id}/restore", response_model=ProjectResponse)
async def restore_project(
    project_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProjectResponse:
    from pydantic import BaseModel
    class RestoreBody(BaseModel):
        model_config = {"extra": "forbid"}
        expected_revision: int
    import json
    body_bytes = await request.body()
    try:
        data = json.loads(body_bytes)
        body = RestoreBody(**data)
    except Exception:
        env = make_error_envelope("validation_failed", "expected_revision required.", request_id=_req_id(request))
        raise HTTPException(status_code=422, detail=env.model_dump())
    svc = _get_svc(request)
    response, conflict = await svc.restore_project(project_id, body.expected_revision)
    if response is None:
        env = make_error_envelope("project_not_found", "Project not found.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    if conflict:
        env = make_error_envelope("project_revision_conflict", "Project revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response
