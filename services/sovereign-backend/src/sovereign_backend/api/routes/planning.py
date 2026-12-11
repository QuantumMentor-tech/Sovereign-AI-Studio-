"""
Authenticated API routes for Phase 8 Step 45:
Planning and Task-Decomposition Engine.
No execute endpoint exists in Step 45.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.planning import PlanningService
from sovereign_backend.planning.models import PlanningStrategy, RiskLevel, StepKind

__all__ = ["planning_router"]
planning_router = APIRouter()


class PlanCreateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    strategy: PlanningStrategy = "deterministic-template"


class PlanActionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


class PlanStepAddBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    step_kind: StepKind = "analysis"
    sequence_hint: int = Field(default=100, ge=1, le=10_000)
    risk_level: RiskLevel = "low"
    requires_human_confirmation: bool = False
    requires_human_review: bool = False


class PlanStepUpdateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Optional[str] = Field(default=None, min_length=1, max_length=160)
    description: Optional[str] = Field(default=None, max_length=2000)
    sequence_hint: Optional[int] = Field(default=None, ge=1, le=10_000)
    preferred_route_type: Optional[str] = Field(default=None, max_length=64)
    requires_human_confirmation: Optional[bool] = None
    requires_human_review: Optional[bool] = None


class PlanDependencyAddBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    predecessor_step_id: str = Field(min_length=1, max_length=120)
    successor_step_id: str = Field(min_length=1, max_length=120)


def _get_service(request: Request) -> PlanningService:
    svc = getattr(request.app.state, "planning_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Planning service unavailable.")
    return svc


@planning_router.post("/api/v1/task-requests/{task_request_id}/plans")
def create_plan(
    task_request_id: str,
    body: PlanCreateBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.create_plan(task_request_id=task_request_id, strategy=body.strategy)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.get("/api/v1/task-requests/{task_request_id}/plans")
def list_plans(
    task_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"items": [asdict(p) for p in svc.list_plans(task_request_id)]}


@planning_router.get("/api/v1/plans/{plan_id}")
def get_plan(
    plan_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    plan = svc.get_plan(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found.")
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/validate")
def validate_plan(
    plan_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan, result = svc.validate_plan(plan_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"plan": asdict(plan), "validation_result": result}


@planning_router.post("/api/v1/plans/{plan_id}/simulate")
def simulate_plan(
    plan_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        report = svc.simulate_plan(plan_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"simulation": asdict(report)}


@planning_router.post("/api/v1/plans/{plan_id}/approve")
def approve_plan(
    plan_id: str,
    body: PlanActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.approve_plan(plan_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/reject")
def reject_plan(
    plan_id: str,
    body: PlanActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.reject_plan(plan_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/revise")
def revise_plan(
    plan_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.revise_plan(plan_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/steps")
def add_plan_step(
    plan_id: str,
    body: PlanStepAddBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.add_step(
            plan_id=plan_id,
            title=body.title,
            description=body.description,
            step_kind=body.step_kind,
            sequence_hint=body.sequence_hint,
            risk_level=body.risk_level,
            requires_human_confirmation=body.requires_human_confirmation,
            requires_human_review=body.requires_human_review,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.patch("/api/v1/plans/{plan_id}/steps/{plan_step_id}")
def update_plan_step(
    plan_id: str,
    plan_step_id: str,
    body: PlanStepUpdateBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.update_step(
            plan_id=plan_id,
            plan_step_id=plan_step_id,
            title=body.title,
            description=body.description,
            sequence_hint=body.sequence_hint,
            preferred_route_type=body.preferred_route_type,
            requires_human_confirmation=body.requires_human_confirmation,
            requires_human_review=body.requires_human_review,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/steps/{plan_step_id}/remove")
def remove_plan_step(
    plan_id: str,
    plan_step_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.remove_step(plan_id=plan_id, plan_step_id=plan_step_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.post("/api/v1/plans/{plan_id}/dependencies")
def add_plan_dependency(
    plan_id: str,
    body: PlanDependencyAddBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.add_dependency(
            plan_id=plan_id,
            predecessor_step_id=body.predecessor_step_id,
            successor_step_id=body.successor_step_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plan": asdict(plan)}


@planning_router.delete("/api/v1/plans/{plan_id}/dependencies/{dependency_id}")
def remove_plan_dependency(
    plan_id: str,
    dependency_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        plan = svc.remove_dependency(plan_id=plan_id, dependency_id=dependency_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"plan": asdict(plan)}
