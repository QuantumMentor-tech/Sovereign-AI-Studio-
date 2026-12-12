"""
Authenticated API routes for Phase 8 Step 49:
Execution, Retry, Recovery, and Rollback.
All endpoints require loopback bearer auth (`require_auth`).
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.execution import (
    ExecutionCoordinator,
    ExecutionStartRequest,
    StepExecutionBinding,
)
from sovereign_backend.execution.authorization_consumption import AuthorizationConsumptionError
from sovereign_backend.execution.preflight import ExecutionPreflightError
from sovereign_backend.execution.rollback import RollbackValidationError

__all__ = ["execution_router"]
execution_router = APIRouter()


class StepBindingBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    plan_step_id: str = Field(min_length=1, max_length=120)
    selection_decision_id: str = Field(min_length=1, max_length=120)
    authorization_grant_id: str = Field(min_length=1, max_length=120)
    execution_kind: str = Field(min_length=1, max_length=64)
    input_overrides: dict[str, Any] = Field(default_factory=dict)


class StartExecutionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step_bindings: list[StepBindingBody] = Field(min_length=1, max_length=100)
    requested_by: str = Field(default="user", min_length=1, max_length=120)
    dry_run: bool = False


class CheckpointDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decided_by: str = Field(default="user", min_length=1, max_length=120)
    note: Optional[str] = Field(default=None, max_length=1000)


class RollbackBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope: str = Field(default="full-run", min_length=1, max_length=32)
    target_step_id: Optional[str] = Field(default=None, max_length=120)
    reason: str = Field(default="user_requested", min_length=1, max_length=500)


def _get_coordinator(request: Request) -> ExecutionCoordinator:
    coord = getattr(request.app.state, "execution_coordinator", None)
    if coord is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "execution_service_unavailable",
                "message": "Execution coordinator is not initialized.",
            },
        )
    return coord


@execution_router.post("/api/v1/plans/{plan_id}/executions")
async def start_plan_execution(
    plan_id: str,
    body: StartExecutionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    req = ExecutionStartRequest(
        plan_id=plan_id,
        step_bindings=[
            StepExecutionBinding(
                plan_step_id=b.plan_step_id,
                selection_decision_id=b.selection_decision_id,
                authorization_grant_id=b.authorization_grant_id,
                execution_kind=b.execution_kind,
                input_overrides=b.input_overrides,
            )
            for b in body.step_bindings
        ],
        requested_by=body.requested_by,
        dry_run=body.dry_run,
    )
    try:
        run = await coord.start_execution(req)
        return {
            "execution_run": asdict(run),
            "steps": [asdict(s) for s in coord.repo.list_steps(run.execution_run_id)],
        }
    except (ExecutionPreflightError, AuthorizationConsumptionError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "execution_preflight_failed", "message": str(exc)},
        ) from exc


@execution_router.get("/api/v1/executions")
def list_executions(
    request: Request,
    plan_id: Optional[str] = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    runs = coord.repo.list_runs(plan_id=plan_id, limit=limit)
    return {"executions": [asdict(r) for r in runs]}


@execution_router.get("/api/v1/executions/{execution_run_id}")
def get_execution(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    run = coord.repo.get_run(execution_run_id)
    if run is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": "Execution run not found."},
        )
    return {
        "execution_run": asdict(run),
        "steps": [asdict(s) for s in coord.repo.list_steps(execution_run_id)],
        "human_checkpoints": [asdict(c) for c in coord.repo.list_human_checkpoints(execution_run_id)],
        "rollbacks": [asdict(rb) for rb in coord.repo.list_rollbacks(execution_run_id)],
    }


@execution_router.get("/api/v1/executions/{execution_run_id}/steps")
def list_execution_steps(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    if coord.repo.get_run(execution_run_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": "Execution run not found."},
        )
    return {
        "steps": [asdict(s) for s in coord.repo.list_steps(execution_run_id)],
        "attempts": [asdict(a) for a in coord.repo.list_attempts(execution_run_id)],
    }


@execution_router.get("/api/v1/executions/{execution_run_id}/outputs")
def list_execution_outputs(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    if coord.repo.get_run(execution_run_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": "Execution run not found."},
        )
    return {
        "outputs": [asdict(o) for o in coord.repo.list_outputs(execution_run_id)],
    }


@execution_router.post("/api/v1/executions/{execution_run_id}/cancel")
async def cancel_execution(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.cancel_execution(execution_run_id)
        return {"execution_run": asdict(run)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/executions/{execution_run_id}/resume")
async def resume_execution(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.resume_execution(execution_run_id)
        return {
            "execution_run": asdict(run),
            "steps": [asdict(s) for s in coord.repo.list_steps(execution_run_id)],
        }
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "execution_resume_invalid", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/executions/{execution_run_id}/terminate")
async def terminate_execution(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.terminate_execution(execution_run_id)
        return {"execution_run": asdict(run)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/executions/{execution_run_id}/rollback")
def rollback_execution(
    execution_run_id: str,
    body: RollbackBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        rb = coord.rollback_execution(
            execution_run_id,
            scope=body.scope,
            target_step_id=body.target_step_id,
            reason=body.reason,
        )
        run = coord.repo.get_run(execution_run_id)
        return {
            "rollback": asdict(rb),
            "execution_run": asdict(run) if run else None,
        }
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": str(exc)},
        ) from exc
    except (RollbackValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "execution_rollback_invalid", "message": str(exc)},
        ) from exc


@execution_router.get("/api/v1/executions/{execution_run_id}/recovery-options")
def get_recovery_options(
    execution_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        return {"recovery_options": coord.get_recovery_options(execution_run_id)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "execution_not_found", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/execution-checkpoints/{checkpoint_id}/approve")
async def approve_checkpoint(
    checkpoint_id: str,
    body: CheckpointDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.approve_checkpoint(
            checkpoint_id, decided_by=body.decided_by, note=body.note
        )
        return {"execution_run": asdict(run)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "checkpoint_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "checkpoint_decision_invalid", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/execution-checkpoints/{checkpoint_id}/reject")
async def reject_checkpoint(
    checkpoint_id: str,
    body: CheckpointDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.reject_checkpoint(
            checkpoint_id, decided_by=body.decided_by, note=body.note
        )
        return {"execution_run": asdict(run)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "checkpoint_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "checkpoint_decision_invalid", "message": str(exc)},
        ) from exc


@execution_router.post("/api/v1/execution-checkpoints/{checkpoint_id}/request-revision")
async def request_checkpoint_revision(
    checkpoint_id: str,
    body: CheckpointDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    coord = _get_coordinator(request)
    try:
        run = await coord.request_checkpoint_revision(
            checkpoint_id, decided_by=body.decided_by, note=body.note
        )
        return {"execution_run": asdict(run)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "checkpoint_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "checkpoint_decision_invalid", "message": str(exc)},
        ) from exc
