"""
Authenticated API routes for Phase 10 Step 58: Conversation and Session Memory.
Strictly scoped to session_id; no cross-session or global memory endpoints exist.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.memory import MemorySensitivityError, SessionMemoryService

__all__ = ["session_memory_router"]
session_memory_router = APIRouter()


class UpdateMemorySettingsBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: str = Field(min_length=1, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    memory_mode: str = Field(min_length=1, max_length=40)
    compaction_policy: str = Field(default="manual", min_length=1, max_length=40)
    external_extraction: bool = False
    retention_days: int = Field(default=30, ge=1, le=365)
    archived: bool = False


class ExtractCandidatesBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: str = Field(min_length=1, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    messages: list[dict[str, Any]] = Field(default_factory=list, max_length=500)


class ApproveCandidateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    edited_title: Optional[str] = Field(default=None, max_length=200)
    edited_summary: Optional[str] = Field(default=None, max_length=2000)


class RevisionOnlyBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


class EditMemoryItemBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    title: Optional[str] = Field(default=None, max_length=200)
    safe_summary: Optional[str] = Field(default=None, max_length=2000)


class CreateSummaryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    covered_message_start: int = Field(ge=0)
    covered_message_end: int = Field(ge=0)
    summary_text: str = Field(min_length=1, max_length=8000)
    summarizer_kind: str = Field(default="deterministic", max_length=40)


class CompactSessionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    covered_message_start: int = Field(ge=0)
    covered_message_end: int = Field(ge=0)
    summary_text: str = Field(min_length=1, max_length=8000)
    preserved_recent_count: int = Field(default=4, ge=1, le=50)


class ResolveConflictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resolution_state: str = Field(min_length=1, max_length=40)
    winning_item_id: Optional[str] = Field(default=None, max_length=120)


class ExportMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    export_format: str = Field(default="json", max_length=20)


def _get_svc(request: Request) -> SessionMemoryService:
    svc = getattr(request.app.state, "session_memory_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail={"error_code": "session_memory_unavailable", "message": "Session memory service is not initialized."})
    return svc


@session_memory_router.get("/api/v1/sessions/{session_id}/memory/settings")
async def get_memory_settings(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"settings": _get_svc(request).get_or_default_settings(session_id)}


@session_memory_router.put("/api/v1/sessions/{session_id}/memory/settings")
async def update_memory_settings(
    session_id: str,
    body: UpdateMemorySettingsBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        s = _get_svc(request).update_settings(
            session_id,
            project_id=body.project_id,
            workspace_id=body.workspace_id,
            memory_mode=body.memory_mode,
            compaction_policy=body.compaction_policy,
            external_extraction=body.external_extraction,
            retention_days=body.retention_days,
            archived=body.archived,
        )
        return {"settings": s}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "memory_policy_denied", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "memory_invalid_settings", "message": str(exc)})


@session_memory_router.get("/api/v1/sessions/{session_id}/memory/items")
async def list_memory_items(
    session_id: str,
    request: Request,
    status: Optional[str] = Query(default=None, max_length=40),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"items": _get_svc(request).repo.list_items(session_id, status=status)}


@session_memory_router.get("/api/v1/sessions/{session_id}/memory/items/{memory_item_id}")
async def get_memory_item(
    session_id: str,
    memory_item_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    item = _get_svc(request).repo.get_item(session_id, memory_item_id)
    if item is None:
        raise HTTPException(status_code=404, detail={"error_code": "memory_item_not_found", "message": "Memory item not found in this session."})
    return {"item": item}


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/candidates/extract")
async def extract_memory_candidates(
    session_id: str,
    body: ExtractCandidatesBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        cands = _get_svc(request).extract_candidates(
            session_id,
            project_id=body.project_id,
            workspace_id=body.workspace_id,
            messages=body.messages,
        )
        return {"candidates": cands}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "memory_extraction_disabled", "message": str(exc)})


@session_memory_router.get("/api/v1/sessions/{session_id}/memory/candidates")
async def list_memory_candidates(
    session_id: str,
    request: Request,
    status: Optional[str] = Query(default=None, max_length=40),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"candidates": _get_svc(request).repo.list_candidates(session_id, status=status)}


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/candidates/{candidate_id}/approve")
async def approve_memory_candidate(
    session_id: str,
    candidate_id: str,
    body: ApproveCandidateBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        item = _get_svc(request).approve_candidate(
            session_id,
            candidate_id,
            expected_revision=body.expected_revision,
            edited_title=body.edited_title,
            edited_summary=body.edited_summary,
        )
        return {"item": item}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "candidate_not_found", "message": str(exc)})
    except MemorySensitivityError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "memory_sensitivity_blocked", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "candidate_conflict", "message": str(exc)})


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/candidates/{candidate_id}/reject")
async def reject_memory_candidate(
    session_id: str,
    candidate_id: str,
    body: RevisionOnlyBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        cand = _get_svc(request).reject_candidate(session_id, candidate_id, expected_revision=body.expected_revision)
        return {"candidate": cand}
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "candidate_conflict", "message": str(exc)})


@session_memory_router.patch("/api/v1/sessions/{session_id}/memory/items/{memory_item_id}")
async def edit_memory_item(
    session_id: str,
    memory_item_id: str,
    body: EditMemoryItemBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        item = _get_svc(request).edit_item(
            session_id,
            memory_item_id,
            expected_revision=body.expected_revision,
            title=body.title,
            safe_summary=body.safe_summary,
        )
        return {"item": item}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "memory_item_not_found", "message": str(exc)})
    except MemorySensitivityError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "memory_sensitivity_blocked", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "memory_item_conflict", "message": str(exc)})


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/items/{memory_item_id}/delete")
async def delete_memory_item(
    session_id: str,
    memory_item_id: str,
    body: RevisionOnlyBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        item = _get_svc(request).delete_item(session_id, memory_item_id, expected_revision=body.expected_revision)
        return {"item": item}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "memory_item_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "memory_item_conflict", "message": str(exc)})


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/items/{memory_item_id}/mark-contradicted")
async def mark_memory_contradicted(
    session_id: str,
    memory_item_id: str,
    body: RevisionOnlyBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        item = _get_svc(request).mark_contradicted(session_id, memory_item_id, expected_revision=body.expected_revision)
        return {"item": item}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "memory_item_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "memory_item_conflict", "message": str(exc)})


@session_memory_router.get("/api/v1/sessions/{session_id}/summaries")
async def list_session_summaries(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"summaries": _get_svc(request).repo.list_summaries(session_id)}


@session_memory_router.post("/api/v1/sessions/{session_id}/summaries")
async def create_session_summary(
    session_id: str,
    body: CreateSummaryBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        sm = _get_svc(request).create_summary(
            session_id,
            covered_message_start=body.covered_message_start,
            covered_message_end=body.covered_message_end,
            summary_text=body.summary_text,
            summarizer_kind=body.summarizer_kind,
        )
        return {"summary": sm}
    except MemorySensitivityError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "summary_sensitivity_blocked", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "summary_invalid", "message": str(exc)})


@session_memory_router.post("/api/v1/sessions/{session_id}/compactions")
async def compact_session(
    session_id: str,
    body: CompactSessionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return _get_svc(request).compact_session(
            session_id,
            covered_message_start=body.covered_message_start,
            covered_message_end=body.covered_message_end,
            summary_text=body.summary_text,
            preserved_recent_count=body.preserved_recent_count,
        )
    except MemorySensitivityError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "compaction_sensitivity_blocked", "message": str(exc)})


@session_memory_router.get("/api/v1/sessions/{session_id}/context-preview")
async def preview_session_context(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return _get_svc(request).preview_context(session_id)


@session_memory_router.get("/api/v1/sessions/{session_id}/memory/conflicts")
async def list_memory_conflicts(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"conflicts": _get_svc(request).repo.list_conflicts(session_id)}


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/conflicts/{conflict_id}/resolve")
async def resolve_memory_conflict(
    session_id: str,
    conflict_id: str,
    body: ResolveConflictBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        c = _get_svc(request).resolve_conflict(
            session_id,
            conflict_id,
            resolution_state=body.resolution_state,
            winning_item_id=body.winning_item_id,
        )
        return {"conflict": c}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "conflict_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "invalid_conflict_resolution", "message": str(exc)})


@session_memory_router.post("/api/v1/sessions/{session_id}/memory/export")
async def export_session_memory(
    session_id: str,
    body: ExportMemoryBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return _get_svc(request).export_memory(session_id, export_format=body.export_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "export_invalid", "message": str(exc)})
