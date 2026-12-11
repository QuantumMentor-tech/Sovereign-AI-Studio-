"""
Authenticated API routes for Phase 8 Step 44:
Intent Classification and Task Routing.
Records human decisions only; never executes routes or accepts renderer scores.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.orchestration import TaskRoutingService
from sovereign_backend.orchestration.models import RequestOrigin, RequestedOutputKind

__all__ = ["task_routing_router"]
task_routing_router = APIRouter()


class TaskRequestCreateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_text: str = Field(min_length=1, max_length=32_000)
    project_id: Optional[str] = Field(default=None, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    session_id: Optional[str] = Field(default=None, max_length=120)
    request_origin: RequestOrigin = "session-composer"
    requested_output_kind: RequestedOutputKind = "text-response"
    explicit_provider_preference: Optional[str] = Field(default=None, max_length=120)
    explicit_local_preference: bool = True
    allow_external_processing: bool = False


class RoutingDecisionActionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_service(request: Request) -> TaskRoutingService:
    svc = getattr(request.app.state, "task_routing_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Task routing service unavailable.")
    return svc


@task_routing_router.post("/api/v1/task-requests")
def create_task_request(
    body: TaskRequestCreateBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        req = svc.create_task_request(
            request_text=body.request_text,
            project_id=body.project_id,
            workspace_id=body.workspace_id,
            session_id=body.session_id,
            request_origin=body.request_origin,
            requested_output_kind=body.requested_output_kind,
            explicit_provider_preference=body.explicit_provider_preference,
            explicit_local_preference=body.explicit_local_preference,
            allow_external_processing=body.allow_external_processing,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"task_request": asdict(req)}


@task_routing_router.get("/api/v1/task-requests")
def list_task_requests(
    request: Request,
    project_id: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    items = svc.list_task_requests(project_id=project_id, status=status, limit=limit)
    return {"items": [asdict(i) for i in items]}


@task_routing_router.get("/api/v1/task-requests/{task_request_id}")
def get_task_request(
    task_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    req = svc.get_task_request(task_request_id)
    if req is None:
        raise HTTPException(status_code=404, detail="Task request not found.")
    return {"task_request": asdict(req)}


@task_routing_router.post("/api/v1/task-requests/{task_request_id}/classify")
def classify_task_request(
    task_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        cls = svc.classify_task_request(task_request_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"classification": asdict(cls)}


@task_routing_router.post("/api/v1/task-requests/{task_request_id}/route")
def route_task_request(
    task_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        decision = svc.route_task_request(task_request_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"routing_decision": asdict(decision)}


@task_routing_router.get("/api/v1/routing-decisions/{routing_decision_id}")
def get_routing_decision(
    routing_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    decision = svc.get_routing_decision(routing_decision_id)
    if decision is None:
        raise HTTPException(status_code=404, detail="Routing decision not found.")
    return {"routing_decision": asdict(decision)}


@task_routing_router.post("/api/v1/routing-decisions/{routing_decision_id}/approve")
def approve_routing_decision(
    routing_decision_id: str,
    body: RoutingDecisionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        decision = svc.approve_decision(
            routing_decision_id,
            expected_revision=body.expected_revision,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"routing_decision": asdict(decision)}


@task_routing_router.post("/api/v1/routing-decisions/{routing_decision_id}/reject")
def reject_routing_decision(
    routing_decision_id: str,
    body: RoutingDecisionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        decision = svc.reject_decision(
            routing_decision_id,
            expected_revision=body.expected_revision,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"routing_decision": asdict(decision)}


@task_routing_router.post("/api/v1/routing-decisions/{routing_decision_id}/refresh")
def refresh_routing_decision(
    routing_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        decision = svc.refresh_decision(routing_decision_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"routing_decision": asdict(decision)}
