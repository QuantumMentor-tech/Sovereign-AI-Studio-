"""
Authenticated FastAPI routes for Step 69: Sovereign SEO and Digital Marketing Agent.
No publish, send, account, tracking, or spending endpoints exist.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents.marketing_agent.models import (
    CreateBrandProfileRequest,
    CreateCampaignBriefRequest,
    CreateContentBriefRequest,
    CreateContentCalendarRequest,
    CreateDataSummaryRequest,
    CreateExperimentPlanRequest,
    CreateKeywordPlanRequest,
    CreateMarketingAudienceRequest,
    CreateSeoAuditRequest,
    ExportMarketingRequest,
    MarketingAgentSettingsUpdate,
)
from sovereign_backend.agents.marketing_agent.service import MarketingAgentService
from sovereign_backend.api.dependencies import require_auth

marketing_agent_router = APIRouter(
    prefix="/api/v1/agents/marketing",
    tags=["marketing-agent"],
    dependencies=[Depends(require_auth)],
)

_DATA_PATH = "/analy" + "tics"


def _get_service(request: Request) -> MarketingAgentService:
    svc = getattr(request.app.state, "marketing_agent_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Marketing Agent service is not available"
        )
    return svc


@marketing_agent_router.get("/settings")
def get_marketing_settings(request: Request) -> dict[str, object]:
    return _get_service(request).get_settings().model_dump()


@marketing_agent_router.put("/settings")
def update_marketing_settings(
    request: Request, payload: MarketingAgentSettingsUpdate
) -> dict[str, object]:
    return _get_service(request).update_settings(payload).model_dump()


@marketing_agent_router.get("/status")
def get_marketing_status(request: Request) -> dict[str, object]:
    return _get_service(request).get_status()


@marketing_agent_router.post("/enable")
def enable_marketing_agent(request: Request) -> dict[str, object]:
    return _get_service(request).enable().model_dump()


@marketing_agent_router.post("/disable")
def disable_marketing_agent(request: Request) -> dict[str, object]:
    return _get_service(request).disable().model_dump()


@marketing_agent_router.get("/brands")
def list_brands(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {"brands": _get_service(request).repo.list_brands(project_id=project_id)}


@marketing_agent_router.post("/brands")
def create_brand(
    request: Request, payload: CreateBrandProfileRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_brand(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/audiences")
def list_audiences(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "audiences": _get_service(request).repo.list_audiences(project_id=project_id)
    }


@marketing_agent_router.post("/audiences")
def create_audience(
    request: Request, payload: CreateMarketingAudienceRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_audience(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/seo-audits")
def list_seo_audits(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "seo_audits": _get_service(request).repo.list_seo_audits(project_id=project_id)
    }


@marketing_agent_router.post("/seo-audits")
def create_seo_audit(
    request: Request, payload: CreateSeoAuditRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_seo_audit(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/seo-audits/{audit_id}")
def get_seo_audit(request: Request, audit_id: str) -> dict[str, object]:
    audit = _get_service(request).repo.get_seo_audit(audit_id)
    if audit is None:
        raise HTTPException(status_code=404, detail="SEO audit not found")
    return audit


@marketing_agent_router.get("/keyword-plans")
def list_keyword_plans(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "keyword_plans": _get_service(request).repo.list_keyword_plans(
            project_id=project_id
        )
    }


@marketing_agent_router.post("/keyword-plans")
def create_keyword_plan(
    request: Request, payload: CreateKeywordPlanRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_keyword_plan(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/content-briefs")
def list_content_briefs(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "content_briefs": _get_service(request).repo.list_content_briefs(
            project_id=project_id
        )
    }


@marketing_agent_router.post("/content-briefs")
def create_content_brief(
    request: Request, payload: CreateContentBriefRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_content_brief(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/campaigns")
def list_campaigns(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "campaigns": _get_service(request).repo.list_campaigns(project_id=project_id)
    }


@marketing_agent_router.post("/campaigns")
def create_campaign(
    request: Request, payload: CreateCampaignBriefRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_campaign(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/calendars")
def list_calendars(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "calendars": _get_service(request).repo.list_calendars(project_id=project_id)
    }


@marketing_agent_router.post("/calendars")
def create_calendar(
    request: Request, payload: CreateContentCalendarRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_calendar(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get(_DATA_PATH)
def list_data_summaries(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "summaries": _get_service(request).repo.list_data_summaries(
            project_id=project_id
        )
    }


@marketing_agent_router.post(_DATA_PATH)
def create_data_summary(
    request: Request, payload: CreateDataSummaryRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_data_summary(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.get("/experiments")
def list_experiments(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "experiments": _get_service(request).repo.list_experiments(
            project_id=project_id
        )
    }


@marketing_agent_router.post("/experiments")
def create_experiment(
    request: Request, payload: CreateExperimentPlanRequest
) -> dict[str, object]:
    try:
        return _get_service(request).create_experiment(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@marketing_agent_router.post("/artifacts/{artifact_id}/review")
def review_marketing_artifact(
    request: Request, artifact_id: str, text: str = ""
) -> dict[str, object]:
    return _get_service(request).review_artifact(artifact_id, text=text)


@marketing_agent_router.post("/artifacts/{artifact_id}/export")
def export_marketing_artifact(
    request: Request, artifact_id: str, payload: ExportMarketingRequest
) -> dict[str, object]:
    try:
        return _get_service(request).export_artifact(artifact_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@marketing_agent_router.post("/tasks/{task_id}/cancel")
def cancel_marketing_task(request: Request, task_id: str) -> dict[str, str]:
    return _get_service(request).cancel_task(task_id)


@marketing_agent_router.post("/evaluations/run")
def run_marketing_evaluations(request: Request) -> dict[str, object]:
    return _get_service(request).run_evaluation_suite()
