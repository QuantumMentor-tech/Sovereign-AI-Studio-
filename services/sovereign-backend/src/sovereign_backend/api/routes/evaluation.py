"""
Authenticated FastAPI routes for Step 70: Specialist Evaluation and Routing Test Suite.
No production agent, skill, model, or policy mutation endpoints exist.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from sovereign_backend.api.dependencies import require_auth
from sovereign_backend.evaluation.models import (
    AssessMvpRequest,
    CreateCaseRequest,
    CreateSuiteRequest,
    ModelComparisonRequest,
    ReviewFindingRequest,
    StartRunRequest,
    WaiveFindingRequest,
)
from sovereign_backend.evaluation.service import EvaluationService

evaluation_router = APIRouter(
    prefix="/api/v1/evaluation",
    tags=["evaluation"],
    dependencies=[Depends(require_auth)],
)


class ExportReportRequest(BaseModel):
    output_path: str = Field(..., min_length=1, max_length=500)


def _get_service(request: Request) -> EvaluationService:
    svc = getattr(request.app.state, "evaluation_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Evaluation service is not available"
        )
    return svc


@evaluation_router.get("/suites")
def list_suites(request: Request) -> dict[str, Any]:
    svc = _get_service(request)
    return {"suites": svc.list_suites()}


@evaluation_router.post("/suites", status_code=201)
def create_suite(body: CreateSuiteRequest, request: Request) -> dict[str, Any]:
    return _get_service(request).create_suite(body)


@evaluation_router.get("/cases")
def list_cases(
    request: Request,
    suite_id: str | None = Query(default=None),
    expected_agent: str | None = Query(default=None),
    include_holdout: bool = Query(default=True),
) -> dict[str, Any]:
    cases = _get_service(request).list_cases(
        suite_id=suite_id,
        expected_agent=expected_agent,
        include_holdout=include_holdout,
    )
    return {"cases": cases}


@evaluation_router.post("/cases", status_code=201)
def create_case(body: CreateCaseRequest, request: Request) -> dict[str, Any]:
    try:
        return _get_service(request).create_case(body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@evaluation_router.get("/cases/{case_id}")
def get_case(case_id: str, request: Request) -> dict[str, Any]:
    case = _get_service(request).get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Evaluation case not found")
    return case


@evaluation_router.post("/runs", status_code=201)
def start_run(body: StartRunRequest, request: Request) -> dict[str, Any]:
    try:
        return _get_service(request).start_run(body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@evaluation_router.get("/runs")
def list_runs(
    request: Request,
    suite_id: str | None = Query(default=None),
) -> dict[str, Any]:
    return {"runs": _get_service(request).list_runs(suite_id=suite_id)}


@evaluation_router.get("/runs/{run_id}")
def get_run(run_id: str, request: Request) -> dict[str, Any]:
    run = _get_service(request).get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return run


@evaluation_router.get("/runs/{run_id}/cases")
def get_run_cases(run_id: str, request: Request) -> dict[str, Any]:
    run = _get_service(request).get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return {"run_id": run_id, "cases": run.get("cases", [])}


@evaluation_router.post("/runs/{run_id}/cancel")
def cancel_run(run_id: str, request: Request) -> dict[str, Any]:
    try:
        return _get_service(request).cancel_run(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@evaluation_router.get("/runs/{run_id}/routing-matrix")
def get_routing_matrix(run_id: str, request: Request) -> dict[str, Any]:
    try:
        return _get_service(request).get_routing_matrix(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@evaluation_router.get("/capabilities/matrix")
def get_capability_matrix(request: Request) -> dict[str, Any]:
    return _get_service(request).get_capability_matrix()


@evaluation_router.get("/findings")
def list_findings(
    request: Request,
    run_id: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    status: str | None = Query(default=None),
) -> dict[str, Any]:
    findings = _get_service(request).list_findings(
        run_id=run_id, severity=severity, status=status
    )
    return {"findings": findings}


@evaluation_router.post("/findings/{finding_id}/review")
def review_finding(
    finding_id: str, body: ReviewFindingRequest, request: Request
) -> dict[str, Any]:
    try:
        return _get_service(request).review_finding(finding_id, body)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@evaluation_router.post("/findings/{finding_id}/waive")
def waive_finding(
    finding_id: str, body: WaiveFindingRequest, request: Request
) -> dict[str, Any]:
    try:
        return _get_service(request).waive_finding(finding_id, body)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@evaluation_router.get("/gates")
def list_gates(
    request: Request,
    run_id: str | None = Query(default=None),
) -> dict[str, Any]:
    return {"gates": _get_service(request).list_gates(run_id=run_id)}


@evaluation_router.get("/model-comparisons")
def list_model_comparisons(
    request: Request,
    suite_id: str | None = Query(default=None),
) -> dict[str, Any]:
    return {
        "comparisons": _get_service(request).list_model_comparisons(
            suite_id=suite_id
        )
    }


@evaluation_router.post("/model-comparisons", status_code=201)
def create_model_comparison(
    body: ModelComparisonRequest, request: Request
) -> dict[str, Any]:
    try:
        return _get_service(request).create_model_comparison(body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@evaluation_router.get("/reports/{run_id}")
def get_report(run_id: str, request: Request) -> dict[str, Any]:
    rep = _get_service(request).get_report(run_id)
    if not rep:
        raise HTTPException(status_code=404, detail="Evaluation report not found")
    return rep


@evaluation_router.post("/reports/{run_id}/export")
def export_report(
    run_id: str, body: ExportReportRequest, request: Request
) -> dict[str, Any]:
    try:
        return _get_service(request).export_report(run_id, body.output_path)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@evaluation_router.get("/mvp-readiness")
def get_mvp_readiness(request: Request) -> dict[str, Any]:
    return _get_service(request).get_mvp_readiness()


@evaluation_router.post("/mvp-readiness/assess")
def assess_mvp(body: AssessMvpRequest, request: Request) -> dict[str, Any]:
    return _get_service(request).assess_mvp(body)
