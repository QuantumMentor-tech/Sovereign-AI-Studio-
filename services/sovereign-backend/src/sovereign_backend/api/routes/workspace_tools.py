"""
Authenticated API routes for Phase 9 Step 52:
Safe File and Workspace Tools.
Never exposes private_canonical_path to renderer.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.workspace_tools import (
    WorkspaceRootValidationError,
    WorkspaceToolsService,
)

__all__ = ["workspace_tools_router"]
workspace_tools_router = APIRouter()


class RegisterWorkspaceRootBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: str = Field(min_length=1, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    safe_name: str = Field(min_length=1, max_length=120)
    canonical_path: str = Field(min_length=1, max_length=2048)


class RevokeRootBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


class ProposalDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> WorkspaceToolsService:
    svc = getattr(request.app.state, "workspace_tools_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "workspace_tools_unavailable",
                "message": "Workspace tools service is not initialized.",
            },
        )
    return svc


@workspace_tools_router.post("/api/v1/workspace-roots/register")
def register_workspace_root(
    body: RegisterWorkspaceRootBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        root = svc.roots.register_root(
            project_id=body.project_id,
            workspace_id=body.workspace_id,
            safe_name=body.safe_name,
            raw_path=body.canonical_path,
        )
        return {"workspace_root": root.to_sanitized_dict()}
    except WorkspaceRootValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "workspace_root_invalid", "message": str(exc)},
        ) from exc


@workspace_tools_router.get("/api/v1/workspace-roots")
def list_workspace_roots(
    request: Request,
    project_id: Optional[str] = Query(default=None, max_length=120),
    workspace_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    roots = svc.repo.list_roots(project_id=project_id, workspace_id=workspace_id)
    return {"workspace_roots": [r.to_sanitized_dict() for r in roots]}


@workspace_tools_router.get("/api/v1/workspace-roots/{workspace_root_id}")
def get_workspace_root(
    workspace_root_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    root = svc.repo.get_root(workspace_root_id)
    if root is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "workspace_root_not_found", "message": "Workspace root not found."},
        )
    return {"workspace_root": root.to_sanitized_dict()}


@workspace_tools_router.post("/api/v1/workspace-roots/{workspace_root_id}/validate")
def validate_workspace_root(
    workspace_root_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        root = svc.roots.validate_root(workspace_root_id)
        return {"workspace_root": root.to_sanitized_dict()}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "workspace_root_not_found", "message": str(exc)},
        ) from exc


@workspace_tools_router.post("/api/v1/workspace-roots/{workspace_root_id}/revoke")
def revoke_workspace_root(
    workspace_root_id: str,
    body: RevokeRootBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        root = svc.roots.revoke_root(workspace_root_id, expected_revision=body.expected_revision)
        return {"workspace_root": root.to_sanitized_dict()}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "workspace_root_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"error_code": "workspace_root_revision_conflict", "message": str(exc)},
        ) from exc


@workspace_tools_router.get("/api/v1/workspace-change-proposals")
def list_change_proposals(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    state: Optional[str] = Query(default=None, max_length=64),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    items = svc.repo.list_proposals(workspace_root_id=workspace_root_id, state=state)
    return {"proposals": [asdict(p) for p in items]}


@workspace_tools_router.get("/api/v1/workspace-change-proposals/{proposal_id}")
def get_change_proposal(
    proposal_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    prop = svc.repo.get_proposal(proposal_id)
    if prop is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "proposal_not_found", "message": "Change proposal not found."},
        )
    return {"proposal": asdict(prop)}


@workspace_tools_router.post("/api/v1/workspace-change-proposals/{proposal_id}/approve")
def approve_change_proposal(
    proposal_id: str,
    body: ProposalDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        prop = svc.proposals.approve_proposal(proposal_id, expected_revision=body.expected_revision)
        return {"proposal": asdict(prop)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "proposal_approve_invalid", "message": str(exc)},
        ) from exc


@workspace_tools_router.post("/api/v1/workspace-change-proposals/{proposal_id}/reject")
def reject_change_proposal(
    proposal_id: str,
    body: ProposalDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        prop = svc.proposals.reject_proposal(proposal_id, expected_revision=body.expected_revision)
        return {"proposal": asdict(prop)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "proposal_reject_invalid", "message": str(exc)},
        ) from exc


@workspace_tools_router.get("/api/v1/workspace-change-operations")
def list_change_operations(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    ops = svc.repo.list_operations(workspace_root_id=workspace_root_id)
    return {"operations": [asdict(o) for o in ops]}


@workspace_tools_router.get("/api/v1/workspace-change-operations/{operation_id}")
def get_change_operation(
    operation_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    op = svc.repo.get_operation(operation_id)
    if op is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "operation_not_found", "message": "Change operation not found."},
        )
    return {"operation": asdict(op)}


@workspace_tools_router.get("/api/v1/workspace-quarantine")
def list_quarantine_items(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    items = svc.repo.list_quarantine_items(workspace_root_id=workspace_root_id)
    return {"quarantine_items": [asdict(i) for i in items]}
