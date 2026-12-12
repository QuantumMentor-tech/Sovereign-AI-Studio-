"""
Authenticated API routes for Phase 8 Step 50:
Task History, Observability, and Decision Tracing.
"""
from __future__ import annotations

import base64
from dataclasses import asdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.observability import ObservabilityService

__all__ = ["observability_router"]
observability_router = APIRouter()


class UpdateRetentionPolicyBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_history_days: int = Field(ge=7, le=365)
    security_audit_days: int = Field(ge=7, le=365)
    performance_metrics_days: int = Field(ge=7, le=365)
    completed_events_days: int = Field(ge=7, le=365)
    failed_events_days: int = Field(ge=7, le=365)


class DiagnosticExportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    limit: int = Field(default=50, ge=1, le=100)


def _get_obs(request: Request) -> ObservabilityService:
    svc = getattr(request.app.state, "observability_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "observability_unavailable",
                "message": "Observability service is not initialized.",
            },
        )
    return svc


@observability_router.get("/api/v1/task-history")
def list_task_history(
    request: Request,
    project_id: Optional[str] = Query(default=None, max_length=120),
    workspace_id: Optional[str] = Query(default=None, max_length=120),
    status: Optional[str] = Query(default=None, max_length=64),
    intent: Optional[str] = Query(default=None, max_length=64),
    route_type: Optional[str] = Query(default=None, max_length=64),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    items = svc.repo.list_task_history(
        project_id=project_id,
        workspace_id=workspace_id,
        status=status,
        intent_category=intent,
        route_type=route_type,
        limit=limit,
        offset=offset,
    )
    return {"items": [asdict(i) for i in items]}


@observability_router.get("/api/v1/task-history/{task_request_id}")
def get_task_history(
    task_request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    root = svc.repo.get_trace_by_task(task_request_id)
    if root is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "task_history_not_found", "message": "Task history not found."},
        )
    return {"task_history": asdict(root)}


@observability_router.get("/api/v1/traces/{trace_id}")
def get_trace(
    trace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    root = svc.repo.get_trace_root(trace_id)
    if root is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "trace_not_found", "message": "Trace not found."},
        )
    return {"trace": asdict(root)}


@observability_router.get("/api/v1/traces/{trace_id}/events")
def list_trace_events(
    trace_id: str,
    request: Request,
    limit: int = Query(default=100, ge=1, le=500),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    if svc.repo.get_trace_root(trace_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "trace_not_found", "message": "Trace not found."},
        )
    return {"events": [asdict(e) for e in svc.repo.list_events(trace_id, limit=limit)]}


@observability_router.get("/api/v1/traces/{trace_id}/spans")
def list_trace_spans(
    trace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    if svc.repo.get_trace_root(trace_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "trace_not_found", "message": "Trace not found."},
        )
    return {"spans": [asdict(s) for s in svc.repo.list_spans(trace_id)]}


@observability_router.get("/api/v1/traces/{trace_id}/decisions")
def list_trace_decisions(
    trace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    if svc.repo.get_trace_root(trace_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "trace_not_found", "message": "Trace not found."},
        )
    return {"decisions": [asdict(d) for d in svc.repo.list_decision_traces(trace_id)]}


@observability_router.get("/api/v1/traces/{trace_id}/transitions")
def list_trace_transitions(
    trace_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    if svc.repo.get_trace_root(trace_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "trace_not_found", "message": "Trace not found."},
        )
    return {"transitions": [asdict(t) for t in svc.repo.list_state_transitions(trace_id)]}


@observability_router.get("/api/v1/observability/performance-summary")
def get_performance_summary(
    request: Request,
    metric_name: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    return svc.performance.summarize(metric_name=metric_name)


@observability_router.get("/api/v1/observability/audit-events")
def list_audit_events(
    request: Request,
    limit: int = Query(default=50, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    return {"audit_events": [asdict(e) for e in svc.repo.list_audit_events(limit=limit)]}


@observability_router.get("/api/v1/observability/retention-policy")
def get_retention_policy(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    return {"retention_policy": asdict(svc.retention.get_policy())}


@observability_router.put("/api/v1/observability/retention-policy")
def update_retention_policy(
    body: UpdateRetentionPolicyBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    try:
        policy = svc.retention.update_policy(
            task_history_days=body.task_history_days,
            security_audit_days=body.security_audit_days,
            performance_metrics_days=body.performance_metrics_days,
            completed_events_days=body.completed_events_days,
            failed_events_days=body.failed_events_days,
        )
        return {"retention_policy": asdict(policy)}
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "invalid_retention_policy", "message": str(exc)},
        ) from exc


@observability_router.post("/api/v1/observability/retention/run")
def run_retention(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    run = svc.retention.run_pruning()
    svc.audit.record(
        action_kind="history-pruned",
        actor_kind="user",
        entity_kind="retention-run",
        entity_id=run.retention_run_id,
        outcome="succeeded",
        safe_reason_code="bounded_retention_prune",
    )
    return {"retention_run": asdict(run)}


@observability_router.post("/api/v1/observability/diagnostics/export")
def export_diagnostics(
    body: DiagnosticExportBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    record, archive_bytes = svc.diagnostics.build_sanitized_package(limit=body.limit)
    svc.audit.record(
        action_kind="diagnostic-export-created",
        actor_kind="user",
        entity_kind="diagnostic-export",
        entity_id=record.export_id,
        outcome="succeeded",
        safe_reason_code="sanitized_diagnostic_export",
    )
    return {
        "export": asdict(record),
        "archive_base64": base64.b64encode(archive_bytes).decode("ascii"),
    }


@observability_router.get("/api/v1/observability/diagnostics/exports")
def list_diagnostic_exports(
    request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_obs(request)
    return {"exports": [asdict(e) for e in svc.repo.list_diagnostic_exports(limit=limit)]}
