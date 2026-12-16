"""
Authenticated FastAPI routes for Step 66: Sovereign Writing and Publishing Agent.
No publish, post, upload, or email-send endpoint exists.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents.writing_agent.models import (
    CreateDraftRequest,
    CreateOutlineRequest,
    CreateWritingProjectRequest,
    ExportDraftRequest,
    ReviseDraftRequest,
    UpdateWritingProjectRequest,
    WritingAgentSettingsUpdate,
)
from sovereign_backend.agents.writing_agent.service import WritingAgentService
from sovereign_backend.api.dependencies import require_auth

writing_agent_router = APIRouter(
    prefix="/api/v1/agents/writing",
    tags=["writing-agent"],
    dependencies=[Depends(require_auth)],
)


def _get_service(request: Request) -> WritingAgentService:
    svc = getattr(request.app.state, "writing_agent_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Writing Agent service is not available"
        )
    return svc


@writing_agent_router.get("/settings")
def get_writing_settings(request: Request) -> dict[str, object]:
    return _get_service(request).get_settings().model_dump()


@writing_agent_router.put("/settings")
def update_writing_settings(
    request: Request, payload: WritingAgentSettingsUpdate
) -> dict[str, object]:
    return _get_service(request).update_settings(payload).model_dump()


@writing_agent_router.get("/status")
def get_writing_status(request: Request) -> dict[str, object]:
    return _get_service(request).get_status()


@writing_agent_router.post("/enable")
def enable_writing_agent(request: Request) -> dict[str, object]:
    return _get_service(request).enable().model_dump()


@writing_agent_router.post("/disable")
def disable_writing_agent(request: Request) -> dict[str, object]:
    return _get_service(request).disable().model_dump()


@writing_agent_router.get("/projects")
def list_writing_projects(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "projects": [
            p.model_dump() for p in svc.repo.list_projects(project_id=project_id)
        ]
    }


@writing_agent_router.post("/projects")
def create_writing_project(
    request: Request, payload: CreateWritingProjectRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_project(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@writing_agent_router.get("/projects/{project_id}")
def get_writing_project(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    proj = svc.repo.get_project(project_id)
    if proj is None:
        raise HTTPException(status_code=404, detail="Writing project not found")
    return proj.model_dump()


@writing_agent_router.patch("/projects/{project_id}")
def update_writing_project(
    request: Request, project_id: str, payload: UpdateWritingProjectRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.update_project(project_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@writing_agent_router.get("/projects/{project_id}/outline")
def get_writing_outline(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    out = svc.repo.get_outline(project_id)
    if out is None:
        raise HTTPException(status_code=404, detail="Outline not found")
    return out.model_dump()


@writing_agent_router.post("/projects/{project_id}/outline")
def create_writing_outline(
    request: Request, project_id: str, payload: CreateOutlineRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_outline(project_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@writing_agent_router.patch("/projects/{project_id}/outline")
def update_writing_outline(
    request: Request, project_id: str, payload: CreateOutlineRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_outline(project_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@writing_agent_router.post("/projects/{project_id}/outline/approve")
def approve_writing_outline(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.approve_outline(project_id).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@writing_agent_router.get("/projects/{project_id}/drafts")
def list_writing_drafts(request: Request, project_id: str) -> dict[str, object]:
    svc = _get_service(request)
    return {"drafts": [d.model_dump() for d in svc.repo.list_drafts(project_id)]}


@writing_agent_router.post("/projects/{project_id}/drafts")
def create_writing_draft(
    request: Request, project_id: str, payload: CreateDraftRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_draft(project_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@writing_agent_router.get("/drafts/{draft_id}")
def get_writing_draft(request: Request, draft_id: str) -> dict[str, object]:
    svc = _get_service(request)
    draft = svc.repo.get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft.model_dump()


@writing_agent_router.post("/drafts/{draft_id}/revise")
def revise_writing_draft(
    request: Request, draft_id: str, payload: ReviseDraftRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.revise_draft(draft_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@writing_agent_router.post("/drafts/{draft_id}/review")
def review_writing_draft(request: Request, draft_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.review_draft(draft_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@writing_agent_router.get("/drafts/{draft_id}/claims")
def get_writing_claims(request: Request, draft_id: str) -> dict[str, object]:
    return {"claims": _get_service(request).repo.list_claims(draft_id)}


@writing_agent_router.get("/drafts/{draft_id}/citations")
def get_writing_citations(request: Request, draft_id: str) -> dict[str, object]:
    return {"citations": _get_service(request).repo.list_citations(draft_id)}


@writing_agent_router.get("/drafts/{draft_id}/editorial-review")
def get_writing_editorial_review(
    request: Request, draft_id: str
) -> dict[str, object]:
    svc = _get_service(request)
    rev = svc.repo.get_latest_editorial_review(draft_id)
    if rev is None:
        raise HTTPException(status_code=404, detail="Editorial review not found")
    return rev


@writing_agent_router.post("/drafts/{draft_id}/export")
def export_writing_draft(
    request: Request, draft_id: str, payload: ExportDraftRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.export_draft(draft_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@writing_agent_router.post("/tasks/{task_id}/cancel")
def cancel_writing_task(request: Request, task_id: str) -> dict[str, str]:
    return _get_service(request).cancel_task(task_id)


@writing_agent_router.post("/evaluations/run")
def run_writing_evaluations(request: Request) -> dict[str, object]:
    return _get_service(request).run_evaluation_suite()
