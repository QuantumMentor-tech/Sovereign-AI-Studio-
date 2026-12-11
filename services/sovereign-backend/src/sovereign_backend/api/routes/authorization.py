"""
Authenticated API routes for Phase 8 Step 48:
Permission and Human-Approval Gates.
No execute endpoint exists.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.authorization import AuthorizationService
from sovereign_backend.authorization.models import ApprovalScope

__all__ = ["authorization_router"]
authorization_router = APIRouter()


class AuthorizationEvaluateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    selection_decision_id: str = Field(min_length=1, max_length=120)


class ApprovalApproveBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    approval_scope: ApprovalScope = "one-plan-step"
    machine_enforceable_conditions: dict[str, object] = Field(default_factory=dict)
    confirmation: bool = True


class RevisionActionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_service(request: Request) -> AuthorizationService:
    svc = getattr(request.app.state, "authorization_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Authorization service unavailable.")
    return svc


@authorization_router.post("/api/v1/plan-steps/{plan_step_id}/authorization")
def request_authorization(
    plan_step_id: str,
    body: AuthorizationEvaluateBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.evaluate_or_request_authorization(
            plan_step_id=plan_step_id,
            selection_decision_id=body.selection_decision_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"authorization": asdict(dec)}


@authorization_router.get("/api/v1/approval-requests")
def list_approval_requests(
    request: Request,
    status: Optional[str] = Query(default=None),
    gate_kind: Optional[str] = Query(default=None),
    plan_id: Optional[str] = Query(default=None),
    agent_id: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    items = svc.list_approvals(
        status=status,
        gate_kind=gate_kind,
        plan_id=plan_id,
        agent_id=agent_id,
        limit=limit,
    )
    return {"items": [asdict(i) for i in items]}


@authorization_router.get("/api/v1/approval-requests/{approval_request_id}")
def get_approval_request(
    approval_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    req = svc.get_approval(approval_request_id)
    if req is None:
        raise HTTPException(status_code=404, detail="Approval request not found.")
    return {"approval_request": asdict(req)}


@authorization_router.post("/api/v1/approval-requests/{approval_request_id}/approve")
def approve_request(
    approval_request_id: str,
    body: ApprovalApproveBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        req = svc.approve_request(
            approval_request_id,
            expected_revision=body.expected_revision,
            approval_scope=body.approval_scope,
            conditions=body.machine_enforceable_conditions,
            confirmation=body.confirmation,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"approval_request": asdict(req)}


@authorization_router.post("/api/v1/approval-requests/{approval_request_id}/deny")
def deny_request(
    approval_request_id: str,
    body: RevisionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        req = svc.deny_request(approval_request_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"approval_request": asdict(req)}


@authorization_router.post("/api/v1/approval-requests/{approval_request_id}/revoke")
def revoke_approval_request(
    approval_request_id: str,
    body: RevisionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        req = svc.revoke_request(approval_request_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"approval_request": asdict(req)}


@authorization_router.get("/api/v1/authorization-grants/{authorization_grant_id}")
def get_authorization_grant(
    authorization_grant_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    grant = svc.get_grant(authorization_grant_id)
    if grant is None:
        raise HTTPException(status_code=404, detail="Authorization grant not found.")
    return {"grant": asdict(grant)}


@authorization_router.post("/api/v1/authorization-grants/{authorization_grant_id}/revoke")
def revoke_authorization_grant(
    authorization_grant_id: str,
    body: RevisionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        grant = svc.revoke_grant(authorization_grant_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"grant": asdict(grant)}


@authorization_router.post("/api/v1/authorization-grants/{authorization_grant_id}/refresh")
def refresh_authorization_grant(
    authorization_grant_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.refresh_grant(authorization_grant_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"authorization": asdict(dec)}


@authorization_router.get("/api/v1/authorization/policies")
def get_authorization_policies(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"policies": svc.get_policies()}
