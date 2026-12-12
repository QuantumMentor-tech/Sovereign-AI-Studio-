"""
Authenticated API routes for Phase 9 Step 54:
Git and Repository Management Tools.
Local repository only; no remote operations or raw Git arguments.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.git_tools import GitToolsService

__all__ = ["git_tools_router"]
git_tools_router = APIRouter()


class DiscoverReposBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_root_id: str = Field(min_length=1, max_length=120)


class GitRevokeBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


class GitProposalDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> GitToolsService:
    svc = getattr(request.app.state, "git_tools_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "git_tools_unavailable",
                "message": "Git tools service is not initialized.",
            },
        )
    return svc


@git_tools_router.post("/api/v1/git/repositories/discover")
def discover_repositories(
    body: DiscoverReposBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        repos = svc.discover_repositories(body.workspace_root_id)
        return {"repositories": [r.to_sanitized_dict() for r in repos]}
    except (LookupError, PermissionError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "git_discover_failed", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/repositories")
def list_repositories(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    repos = svc.repo.list_repositories(workspace_root_id=workspace_root_id)
    return {"repositories": [r.to_sanitized_dict() for r in repos]}


@git_tools_router.get("/api/v1/git/repositories/{repository_id}")
def get_repository(
    repository_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    rec = svc.repo.get_repository(repository_id)
    if rec is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": "Repository not found."},
        )
    return {"repository": rec.to_sanitized_dict()}


@git_tools_router.post("/api/v1/git/repositories/{repository_id}/validate")
def validate_repository(
    repository_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        rec = svc.validate_repository(repository_id)
        return {"repository": rec.to_sanitized_dict()}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc


@git_tools_router.post("/api/v1/git/repositories/{repository_id}/revoke")
def revoke_repository(
    repository_id: str,
    body: GitRevokeBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        rec = svc.revoke_repository(repository_id, expected_revision=body.expected_revision)
        return {"repository": rec.to_sanitized_dict()}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"error_code": "git_repository_revision_conflict", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/repositories/{repository_id}/status")
def get_repository_status(
    repository_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        return svc.get_status(repository_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/repositories/{repository_id}/changes")
def get_repository_changes(
    repository_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        return svc.get_status(repository_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/repositories/{repository_id}/branches")
def list_repository_branches(
    repository_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        return {"branches": svc.list_branches(repository_id)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/repositories/{repository_id}/history")
def list_repository_history(
    repository_id: str,
    request: Request,
    limit: int = Query(default=50, ge=1, le=500),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        return {"commits": svc.list_history(repository_id, limit=limit)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_repository_not_found", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/proposals")
def list_git_proposals(
    request: Request,
    repository_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    return {"proposals": [asdict(p) for p in svc.repo.list_proposals(repository_id=repository_id)]}


@git_tools_router.get("/api/v1/git/proposals/{proposal_id}")
def get_git_proposal(
    proposal_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    prop = svc.repo.get_proposal(proposal_id)
    if prop is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_proposal_not_found", "message": "Git proposal not found."},
        )
    return {"proposal": asdict(prop)}


@git_tools_router.post("/api/v1/git/proposals/{proposal_id}/approve")
def approve_git_proposal(
    proposal_id: str,
    body: GitProposalDecisionBody,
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
            detail={"error_code": "git_proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "git_proposal_approve_invalid", "message": str(exc)},
        ) from exc


@git_tools_router.post("/api/v1/git/proposals/{proposal_id}/reject")
def reject_git_proposal(
    proposal_id: str,
    body: GitProposalDecisionBody,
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
            detail={"error_code": "git_proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "git_proposal_reject_invalid", "message": str(exc)},
        ) from exc


@git_tools_router.get("/api/v1/git/operations")
def list_git_operations(
    request: Request,
    repository_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    return {"operations": [asdict(o) for o in svc.repo.list_operations(repository_id=repository_id)]}


@git_tools_router.get("/api/v1/git/operations/{operation_id}")
def get_git_operation(
    operation_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    op = svc.repo.get_operation(operation_id)
    if op is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "git_operation_not_found", "message": "Git operation not found."},
        )
    return {"operation": asdict(op)}
