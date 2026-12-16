"""
Authenticated FastAPI routes for Step 68: Sovereign Research Agent.
No arbitrary URL browsing endpoint exists.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents.research_agent.models import (
    CreateResearchPlanRequest,
    CreateResearchProjectRequest,
    DiscoverSourcesRequest,
    ExportReportRequest,
    ResearchAgentSettingsUpdate,
    SourceDecisionRequest,
    SynthesizeResearchRequest,
    UpdateResearchProjectRequest,
)
from sovereign_backend.agents.research_agent.service import ResearchAgentService
from sovereign_backend.api.dependencies import require_auth

research_agent_router = APIRouter(
    prefix="/api/v1/agents/research",
    tags=["research-agent"],
    dependencies=[Depends(require_auth)],
)


def _get_service(request: Request) -> ResearchAgentService:
    svc = getattr(request.app.state, "research_agent_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Research Agent service is not available"
        )
    return svc


@research_agent_router.get("/settings")
def get_research_settings(request: Request) -> dict[str, object]:
    return _get_service(request).get_settings().model_dump()


@research_agent_router.put("/settings")
def update_research_settings(
    request: Request, payload: ResearchAgentSettingsUpdate
) -> dict[str, object]:
    return _get_service(request).update_settings(payload).model_dump()


@research_agent_router.get("/status")
def get_research_status(request: Request) -> dict[str, object]:
    return _get_service(request).get_status()


@research_agent_router.post("/enable")
def enable_research_agent(request: Request) -> dict[str, object]:
    return _get_service(request).enable().model_dump()


@research_agent_router.post("/disable")
def disable_research_agent(request: Request) -> dict[str, object]:
    return _get_service(request).disable().model_dump()


@research_agent_router.get("/projects")
def list_research_projects(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "projects": [
            p.model_dump() for p in svc.repo.list_projects(project_id=project_id)
        ]
    }


@research_agent_router.post("/projects")
def create_research_project(
    request: Request, payload: CreateResearchProjectRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_project(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@research_agent_router.get("/projects/{project_id}")
def get_research_project(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    proj = svc.repo.get_project(project_id)
    if proj is None:
        raise HTTPException(status_code=404, detail="Research project not found")
    return proj.model_dump()


@research_agent_router.patch("/projects/{project_id}")
def update_research_project(
    request: Request, project_id: str, payload: UpdateResearchProjectRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.update_project(project_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.get("/projects/{project_id}/plan")
def get_research_plan(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    plan = svc.repo.get_plan(project_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Research plan not found")
    return plan


@research_agent_router.post("/projects/{project_id}/plan")
def create_research_plan(
    request: Request, project_id: str, payload: CreateResearchPlanRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_plan(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.patch("/projects/{project_id}/plan")
def update_research_plan(
    request: Request, project_id: str, payload: CreateResearchPlanRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_plan(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.post("/projects/{project_id}/plan/approve")
def approve_research_plan(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.approve_plan(project_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.get("/projects/{project_id}/sources")
def list_research_sources(request: Request, project_id: str) -> dict[str, object]:
    return {"sources": _get_service(request).repo.list_sources(project_id)}


@research_agent_router.post("/projects/{project_id}/sources/discover")
def discover_research_sources(
    request: Request, project_id: str, payload: DiscoverSourcesRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return {"sources": svc.discover_project_sources(project_id, payload)}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@research_agent_router.post("/sources/{source_id}/accept")
def accept_research_source(
    request: Request, source_id: str, payload: SourceDecisionRequest | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.accept_source(source_id, reason=payload.reason if payload else None)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.post("/sources/{source_id}/reject")
def reject_research_source(
    request: Request, source_id: str, payload: SourceDecisionRequest | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.reject_source(source_id, reason=payload.reason if payload else None)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.get("/projects/{project_id}/evidence")
def list_research_evidence(request: Request, project_id: str) -> dict[str, object]:
    return {"evidence": _get_service(request).repo.list_evidence(project_id)}


@research_agent_router.get("/projects/{project_id}/claims")
def list_research_claims(request: Request, project_id: str) -> dict[str, object]:
    return {"claims": _get_service(request).repo.list_claims(project_id)}


@research_agent_router.get("/projects/{project_id}/contradictions")
def list_research_contradictions(request: Request, project_id: str) -> dict[str, object]:
    return {"contradictions": _get_service(request).repo.list_contradictions(project_id)}


@research_agent_router.get("/projects/{project_id}/gaps")
def list_research_gaps(request: Request, project_id: str) -> dict[str, object]:
    return {"gaps": _get_service(request).repo.list_gaps(project_id)}


@research_agent_router.post("/projects/{project_id}/synthesize")
def synthesize_research_project(
    request: Request, project_id: str, payload: SynthesizeResearchRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.synthesize(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@research_agent_router.get("/projects/{project_id}/reports")
def list_research_reports(request: Request, project_id: str) -> dict[str, object]:
    return {"reports": _get_service(request).repo.list_reports(project_id)}


@research_agent_router.post("/reports/{report_id}/export")
def export_research_report(
    request: Request, report_id: str, payload: ExportReportRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.export_report(report_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@research_agent_router.post("/tasks/{task_id}/cancel")
def cancel_research_task(request: Request, task_id: str) -> dict[str, str]:
    return _get_service(request).cancel_task(task_id)


@research_agent_router.post("/evaluations/run")
def run_research_evaluations(request: Request) -> dict[str, object]:
    return _get_service(request).run_evaluation_suite()
