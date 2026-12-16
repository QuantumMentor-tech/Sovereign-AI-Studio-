"""
Authenticated FastAPI routes for Step 67: Sovereign Business and Email Agent.
No send, mailbox, calendar, contact, payment, or contract-signing endpoint exists.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents.business_agent.models import (
    BusinessAgentSettingsUpdate,
    BusinessExportRequest,
    CreateActionItemRequest,
    CreateBusinessDocumentRequest,
    CreateEmailDraftRequest,
    CreateMeetingAgendaRequest,
    CreateMeetingNotesRequest,
    UpdateActionItemRequest,
    UpdateEmailDraftRequest,
)
from sovereign_backend.agents.business_agent.service import BusinessAgentService
from sovereign_backend.api.dependencies import require_auth

business_agent_router = APIRouter(
    prefix="/api/v1/agents/business",
    tags=["business-agent"],
    dependencies=[Depends(require_auth)],
)


def _get_service(request: Request) -> BusinessAgentService:
    svc = getattr(request.app.state, "business_agent_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Business Agent service is not available"
        )
    return svc


@business_agent_router.get("/settings")
def get_business_settings(request: Request) -> dict[str, object]:
    return _get_service(request).get_settings().model_dump()


@business_agent_router.put("/settings")
def update_business_settings(
    request: Request, payload: BusinessAgentSettingsUpdate
) -> dict[str, object]:
    return _get_service(request).update_settings(payload).model_dump()


@business_agent_router.get("/status")
def get_business_status(request: Request) -> dict[str, object]:
    return _get_service(request).get_status()


@business_agent_router.post("/enable")
def enable_business_agent(request: Request) -> dict[str, object]:
    return _get_service(request).enable().model_dump()


@business_agent_router.post("/disable")
def disable_business_agent(request: Request) -> dict[str, object]:
    return _get_service(request).disable().model_dump()


@business_agent_router.get("/email-drafts")
def list_email_drafts(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "email_drafts": [
            d.model_dump() for d in svc.repo.list_email_drafts(project_id=project_id)
        ]
    }


@business_agent_router.post("/email-drafts")
def create_email_draft(
    request: Request, payload: CreateEmailDraftRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_email_draft(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.get("/email-drafts/{draft_id}")
def get_email_draft(request: Request, draft_id: str) -> dict[str, object]:
    svc = _get_service(request)
    draft = svc.repo.get_email_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Email draft not found")
    return draft.model_dump()


@business_agent_router.patch("/email-drafts/{draft_id}")
def update_email_draft(
    request: Request, draft_id: str, payload: UpdateEmailDraftRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.update_email_draft(draft_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.post("/email-drafts/{draft_id}/review")
def review_email_draft(request: Request, draft_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.review_email_draft(draft_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@business_agent_router.post("/email-drafts/{draft_id}/export")
def export_email_draft(
    request: Request, draft_id: str, payload: BusinessExportRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.export_email_draft(draft_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@business_agent_router.get("/meetings/agendas")
def list_agendas(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {"agendas": _get_service(request).repo.list_agendas(project_id=project_id)}


@business_agent_router.post("/meetings/agendas")
def create_agenda(
    request: Request, payload: CreateMeetingAgendaRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_agenda(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.get("/meetings/notes")
def list_meeting_notes(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "meeting_notes": _get_service(request).repo.list_meeting_notes(
            project_id=project_id
        )
    }


@business_agent_router.post("/meetings/notes")
def create_meeting_notes(
    request: Request, payload: CreateMeetingNotesRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_meeting_notes(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.get("/action-items")
def list_action_items(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    return {
        "action_items": _get_service(request).repo.list_action_items(
            project_id=project_id
        )
    }


@business_agent_router.post("/action-items")
def create_action_item(
    request: Request, payload: CreateActionItemRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_action_item(payload)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.patch("/action-items/{action_item_id}")
def update_action_item(
    request: Request, action_item_id: str, payload: UpdateActionItemRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.update_action_item(action_item_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@business_agent_router.get("/documents")
def list_business_documents(
    request: Request, project_id: str | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "documents": [
            d.model_dump() for d in svc.repo.list_documents(project_id=project_id)
        ]
    }


@business_agent_router.post("/documents")
def create_business_document(
    request: Request, payload: CreateBusinessDocumentRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_document(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@business_agent_router.get("/documents/{document_id}")
def get_business_document(request: Request, document_id: str) -> dict[str, object]:
    svc = _get_service(request)
    doc = svc.repo.get_document(document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Business document not found")
    return doc.model_dump()


@business_agent_router.post("/documents/{document_id}/review")
def review_business_document(request: Request, document_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.review_document(document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@business_agent_router.post("/documents/{document_id}/export")
def export_business_document(
    request: Request, document_id: str, payload: BusinessExportRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.export_document(document_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@business_agent_router.post("/tasks/{task_id}/cancel")
def cancel_business_task(request: Request, task_id: str) -> dict[str, str]:
    return _get_service(request).cancel_task(task_id)


@business_agent_router.post("/evaluations/run")
def run_business_evaluations(request: Request) -> dict[str, object]:
    return _get_service(request).run_evaluation_suite()
