"""
Authenticated API routes for Phase 8 Step 47:
Model Selection, Confidence, and Fallback Routing.
No execute endpoint exists.
"""
from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.selection import ModelSelectionService

__all__ = ["model_selection_router"]
model_selection_router = APIRouter()


class SelectionCreateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    agent_id: str = Field(min_length=3, max_length=80)
    skill_id: str = Field(min_length=3, max_length=120)
    required_input_tokens: int = Field(default=512, ge=1, le=2_000_000)
    requested_output_tokens: int = Field(default=512, ge=1, le=131_072)


class SelectionActionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_service(request: Request) -> ModelSelectionService:
    svc = getattr(request.app.state, "model_selection_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Model selection service unavailable.")
    return svc


@model_selection_router.post("/api/v1/plan-steps/{plan_step_id}/selection")
def create_selection_request(
    plan_step_id: str,
    body: SelectionCreateBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        req = svc.create_selection_request(
            plan_step_id=plan_step_id,
            agent_id=body.agent_id,
            skill_id=body.skill_id,
            required_input_tokens=body.required_input_tokens,
            requested_output_tokens=body.requested_output_tokens,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"selection_request": asdict(req)}


@model_selection_router.get("/api/v1/selection-requests/{selection_request_id}")
def get_selection_request(
    selection_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    req = svc.get_request(selection_request_id)
    if req is None:
        raise HTTPException(status_code=404, detail="Selection request not found.")
    return {"selection_request": asdict(req)}


@model_selection_router.post("/api/v1/selection-requests/{selection_request_id}/evaluate")
def evaluate_selection(
    selection_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.evaluate_selection(selection_request_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"selection_decision": asdict(dec)}


@model_selection_router.get("/api/v1/selection-decisions/{selection_decision_id}")
def get_selection_decision(
    selection_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    dec = svc.get_decision(selection_decision_id)
    if dec is None:
        raise HTTPException(status_code=404, detail="Selection decision not found.")
    return {"selection_decision": asdict(dec)}


@model_selection_router.get("/api/v1/selection-decisions/{selection_decision_id}/candidates")
def list_selection_candidates(
    selection_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    dec = svc.get_decision(selection_decision_id)
    if dec is None:
        raise HTTPException(status_code=404, detail="Selection decision not found.")
    return {"items": [asdict(c) for c in dec.candidates]}


@model_selection_router.get("/api/v1/selection-decisions/{selection_decision_id}/fallback-route")
def get_fallback_route(
    selection_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    dec = svc.get_decision(selection_decision_id)
    if dec is None:
        raise HTTPException(status_code=404, detail="Selection decision not found.")
    return {"fallback_route": asdict(dec.fallback_route) if dec.fallback_route else None}


@model_selection_router.post("/api/v1/selection-decisions/{selection_decision_id}/refresh")
def refresh_selection_decision(
    selection_decision_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.refresh_decision(selection_decision_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"selection_decision": asdict(dec)}


@model_selection_router.post("/api/v1/selection-decisions/{selection_decision_id}/accept-for-gating")
def accept_for_gating(
    selection_decision_id: str,
    body: SelectionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.accept_for_gating(selection_decision_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"selection_decision": asdict(dec)}


@model_selection_router.post("/api/v1/selection-decisions/{selection_decision_id}/reject")
def reject_selection_decision(
    selection_decision_id: str,
    body: SelectionActionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        dec = svc.reject_decision(selection_decision_id, expected_revision=body.expected_revision)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"selection_decision": asdict(dec)}
