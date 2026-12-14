"""
Authenticated API routes for Phase 9 Step 56:
Document, Spreadsheet, Email-Draft, and Structured-Data Tools.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.productivity_tools import ProductivityToolsService

__all__ = ["productivity_tools_router"]
productivity_tools_router = APIRouter()


class InspectProductivityBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_root_id: str = Field(min_length=1, max_length=120)
    relative_path: str = Field(min_length=1, max_length=1024)


class CreateEmailDraftBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    to: list[str] = Field(min_length=1, max_length=50)
    cc: list[str] = Field(default_factory=list, max_length=50)
    bcc: list[str] = Field(default_factory=list, max_length=50)
    subject: str = Field(min_length=1, max_length=500)
    plain_text_body: str = Field(min_length=1, max_length=50_000)
    in_reply_to: Optional[str] = Field(default=None, max_length=300)
    references: list[str] = Field(default_factory=list, max_length=50)


class UpdateEmailDraftBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    to: list[str] = Field(min_length=1, max_length=50)
    cc: list[str] = Field(default_factory=list, max_length=50)
    bcc: list[str] = Field(default_factory=list, max_length=50)
    subject: str = Field(min_length=1, max_length=500)
    plain_text_body: str = Field(min_length=1, max_length=50_000)


class TransformationDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> ProductivityToolsService:
    svc = getattr(request.app.state, "productivity_tools_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "productivity_tools_unavailable",
                "message": "Productivity tools service is not initialized.",
            },
        )
    return svc


@productivity_tools_router.get("/api/v1/productivity/formats")
async def list_formats(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"formats": svc.list_formats()}


@productivity_tools_router.get("/api/v1/productivity/formats/{format_id}")
async def get_format(
    format_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    fmt = svc.get_format(format_id)
    if fmt is None:
        raise HTTPException(status_code=404, detail={"error_code": "format_not_found", "message": "Format not found."})
    return {"format": fmt}


@productivity_tools_router.post("/api/v1/productivity/inspect")
async def inspect_file(
    body: InspectProductivityBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        return svc.inspect_workspace_file(
            workspace_root_id=body.workspace_root_id,
            relative_path=body.relative_path,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "productivity_access_denied", "message": str(exc)})
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "file_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "productivity_invalid_file", "message": str(exc)})


@productivity_tools_router.get("/api/v1/productivity/documents")
async def list_documents(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"documents": svc.repo.list_documents(workspace_root_id=workspace_root_id)}


@productivity_tools_router.get("/api/v1/productivity/documents/{document_id}")
async def get_document(
    document_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    doc = svc.repo.get_document(document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail={"error_code": "document_not_found", "message": "Document not found."})
    return {"document": doc}


@productivity_tools_router.get("/api/v1/productivity/spreadsheets")
async def list_spreadsheets(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"spreadsheets": svc.repo.list_spreadsheets(workspace_root_id=workspace_root_id)}


@productivity_tools_router.get("/api/v1/productivity/spreadsheets/{workbook_id}")
async def get_spreadsheet(
    workbook_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    wb = svc.repo.get_spreadsheet(workbook_id)
    if wb is None:
        raise HTTPException(status_code=404, detail={"error_code": "spreadsheet_not_found", "message": "Spreadsheet not found."})
    return {"spreadsheet": wb}


@productivity_tools_router.get("/api/v1/productivity/email/messages")
async def list_email_messages(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"messages": svc.repo.list_email_messages()}


@productivity_tools_router.get("/api/v1/productivity/email/messages/{message_id}")
async def get_email_message(
    message_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    msg = svc.repo.get_email_message(message_id)
    if msg is None:
        raise HTTPException(status_code=404, detail={"error_code": "email_not_found", "message": "Email message not found."})
    return {"message": msg}


@productivity_tools_router.get("/api/v1/productivity/email/drafts")
async def list_email_drafts(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"drafts": svc.repo.list_email_drafts()}


@productivity_tools_router.get("/api/v1/productivity/email/drafts/{draft_id}")
async def get_email_draft(
    draft_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    d = svc.repo.get_email_draft(draft_id)
    if d is None:
        raise HTTPException(status_code=404, detail={"error_code": "draft_not_found", "message": "Draft not found."})
    return {"draft": d}


@productivity_tools_router.post("/api/v1/productivity/email/drafts")
async def create_email_draft(
    body: CreateEmailDraftBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    d = svc.create_email_draft(
        to=body.to,
        cc=body.cc,
        bcc=body.bcc,
        subject=body.subject,
        plain_text_body=body.plain_text_body,
        in_reply_to=body.in_reply_to,
        references=body.references,
    )
    return {"draft": d}


@productivity_tools_router.patch("/api/v1/productivity/email/drafts/{draft_id}")
async def update_email_draft(
    draft_id: str,
    body: UpdateEmailDraftBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        d = svc.update_email_draft(
            draft_id=draft_id,
            expected_revision=body.expected_revision,
            to=body.to,
            cc=body.cc,
            bcc=body.bcc,
            subject=body.subject,
            plain_text_body=body.plain_text_body,
        )
        return {"draft": d}
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "draft_conflict", "message": str(exc)})


@productivity_tools_router.get("/api/v1/productivity/data/profiles")
async def list_data_profiles(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"profiles": svc.repo.list_data_profiles()}


@productivity_tools_router.get("/api/v1/productivity/data/profiles/{profile_id}")
async def get_data_profile(
    profile_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    p = svc.repo.get_data_profile(profile_id)
    if p is None:
        raise HTTPException(status_code=404, detail={"error_code": "profile_not_found", "message": "Data profile not found."})
    return {"profile": p}


@productivity_tools_router.get("/api/v1/productivity/transformations")
async def list_transformations(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"transformations": svc.repo.list_transformations()}


@productivity_tools_router.get("/api/v1/productivity/transformations/{transformation_id}")
async def get_transformation(
    transformation_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    tr = svc.repo.get_transformation(transformation_id)
    if tr is None:
        raise HTTPException(status_code=404, detail={"error_code": "transformation_not_found", "message": "Transformation not found."})
    return {"transformation": tr}


@productivity_tools_router.post("/api/v1/productivity/transformations/{transformation_id}/approve")
async def approve_transformation(
    transformation_id: str,
    body: TransformationDecisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        tr = svc.approve_transformation(
            transformation_id=transformation_id,
            expected_revision=body.expected_revision,
        )
        return {"transformation": tr}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "transformation_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "transformation_conflict", "message": str(exc)})


@productivity_tools_router.post("/api/v1/productivity/transformations/{transformation_id}/reject")
async def reject_transformation(
    transformation_id: str,
    body: TransformationDecisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        tr = svc.reject_transformation(
            transformation_id=transformation_id,
            expected_revision=body.expected_revision,
        )
        return {"transformation": tr}
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "transformation_conflict", "message": str(exc)})
