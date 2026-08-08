"""
Workspace and selection endpoints — Step 27.
GET    /api/v1/projects/{project_id}/workspaces
POST   /api/v1/projects/{project_id}/workspaces
GET    /api/v1/workspaces/{workspace_id}
PATCH  /api/v1/workspaces/{workspace_id}
POST   /api/v1/workspaces/{workspace_id}/archive
POST   /api/v1/workspaces/{workspace_id}/restore
GET    /api/v1/workspaces/selection
PUT    /api/v1/workspaces/selection
Authentication required. No deletion.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.workspaces.models import (
    WorkspaceCreateRequest, WorkspaceUpdateRequest,
    WorkspaceResponse, WorkspaceListResponse, SelectionUpdateRequest, SelectionResponse,
)

__all__ = ["workspaces_router"]
workspaces_router = APIRouter()
_ERR_DB = "database_unavailable"


def _get_svc(request: Request):
    svc = getattr(request.app.state, "workspace_service", None)
    if svc is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Workspace service unavailable.", request_id=req_id).model_dump(),
        )
    return svc


def _req_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


# Selection endpoints — placed BEFORE /{workspace_id} to avoid routing conflict

@workspaces_router.get("/api/v1/workspaces/selection", response_model=SelectionResponse)
async def get_selection(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> SelectionResponse:
    svc = _get_svc(request)
    return await svc.get_selection()


@workspaces_router.put("/api/v1/workspaces/selection", response_model=SelectionResponse)
async def set_selection(
    body: SelectionUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> SelectionResponse:
    svc = _get_svc(request)
    response, conflict = await svc.set_selection(body)
    if conflict:
        env = make_error_envelope("workspace_selection_revision_conflict", "Selection revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@workspaces_router.get("/api/v1/projects/{project_id}/workspaces", response_model=WorkspaceListResponse)
async def list_workspaces(
    project_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
    status: str | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=100),
) -> WorkspaceListResponse:
    svc = _get_svc(request)
    return await svc.list_workspaces(project_id=project_id, status=status, query=q, limit=limit)


@workspaces_router.post("/api/v1/projects/{project_id}/workspaces", status_code=201, response_model=WorkspaceResponse)
async def create_workspace(
    project_id: str,
    body: WorkspaceCreateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> WorkspaceResponse:
    svc = _get_svc(request)
    response, err = await svc.create_workspace(project_id, body)
    if err == "workspace_name_conflict":
        env = make_error_envelope("workspace_name_conflict", "A workspace with this name already exists.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@workspaces_router.get("/api/v1/workspaces/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> WorkspaceResponse:
    svc = _get_svc(request)
    result = await svc.get_workspace(workspace_id)
    if result is None:
        env = make_error_envelope("workspace_not_found", "Workspace not found.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    return result


@workspaces_router.patch("/api/v1/workspaces/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    body: WorkspaceUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> WorkspaceResponse:
    svc = _get_svc(request)
    response, conflict = await svc.update_workspace(workspace_id, body)
    if conflict:
        env = make_error_envelope("workspace_revision_conflict", "Workspace revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@workspaces_router.post("/api/v1/workspaces/{workspace_id}/archive", response_model=WorkspaceResponse)
async def archive_workspace(
    workspace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> WorkspaceResponse:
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
    response, conflict = await svc.archive_workspace(workspace_id, body.expected_revision)
    if response is None:
        env = make_error_envelope("workspace_not_found", "Workspace not found.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    if conflict:
        env = make_error_envelope("workspace_revision_conflict", "Workspace revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response


@workspaces_router.post("/api/v1/workspaces/{workspace_id}/restore", response_model=WorkspaceResponse)
async def restore_workspace(
    workspace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> WorkspaceResponse:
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
    response, conflict, err_msg = await svc.restore_workspace(workspace_id, body.expected_revision)
    if response is None:
        code = err_msg or "workspace_not_found"
        env = make_error_envelope(code, "Workspace not found or cannot be restored.", request_id=_req_id(request))
        raise HTTPException(status_code=404, detail=env.model_dump())
    if conflict:
        env = make_error_envelope("workspace_revision_conflict", "Workspace revision conflict.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    if err_msg == "workspace_parent_archived":
        env = make_error_envelope("workspace_parent_archived", "Cannot restore workspace: parent project is archived.", request_id=_req_id(request))
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response
