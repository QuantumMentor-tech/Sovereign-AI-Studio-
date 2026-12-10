"""
Generation sessions, messages, context preview, and one-shot generation API endpoints — Step 35.
All endpoints require authentication. Never logs prompt or response content.
"""
from __future__ import annotations
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.sessions.models import (
    ContextPlanResult,
    ContextPreviewRequest,
    GenerationSessionCreate,
    GenerationSessionListResponse,
    GenerationSessionResponse,
    GenerationSessionUpdate,
    SessionGenerateRequest,
    SessionMessageListResponse,
    SessionRevisionAction,
)
from sovereign_backend.sessions.service import GenerationSessionService

__all__ = ["generation_sessions_router"]
generation_sessions_router = APIRouter()


def _require_db(request: Request):
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope("database_unavailable", "Database not available.", request_id=req_id).model_dump(),
        )
    return db


def _get_svc(request: Request) -> GenerationSessionService:
    db = _require_db(request)
    return GenerationSessionService(db._config.db_path, db._config.busy_timeout_ms)


def _raise_domain_error(exc: ValueError) -> None:
    msg = str(exc)
    if "not found" in msg.lower():
        raise HTTPException(status_code=404, detail={"error": msg}) from exc
    if "revision conflict" in msg.lower():
        raise HTTPException(status_code=409, detail={"error": msg}) from exc
    raise HTTPException(status_code=422, detail={"error": msg}) from exc


@generation_sessions_router.get("/api/v1/generation-sessions", response_model=GenerationSessionListResponse)
async def list_generation_sessions(
    request: Request,
    project_id: Optional[str] = Query(default=None),
    workspace_id: Optional[str] = Query(default=None),
    model_id: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    include_archived: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=100),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionListResponse:
    return _get_svc(request).list_sessions(
        project_id=project_id,
        workspace_id=workspace_id,
        model_id=model_id,
        search=search,
        include_archived=include_archived,
        limit=limit,
    )


@generation_sessions_router.post("/api/v1/generation-sessions", response_model=GenerationSessionResponse, status_code=201)
async def create_generation_session(
    request: Request,
    body: GenerationSessionCreate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionResponse:
    try:
        return _get_svc(request).create_session(body)
    except ValueError as exc:
        _raise_domain_error(exc)


@generation_sessions_router.get("/api/v1/generation-sessions/{session_id}", response_model=GenerationSessionResponse)
async def get_generation_session(
    request: Request,
    session_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionResponse:
    sess = _get_svc(request).get_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return sess


@generation_sessions_router.patch("/api/v1/generation-sessions/{session_id}", response_model=GenerationSessionResponse)
async def update_generation_session(
    request: Request,
    session_id: str,
    body: GenerationSessionUpdate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionResponse:
    try:
        sess = _get_svc(request).update_session(session_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return sess


@generation_sessions_router.post("/api/v1/generation-sessions/{session_id}/archive", response_model=GenerationSessionResponse)
async def archive_generation_session(
    request: Request,
    session_id: str,
    body: SessionRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionResponse:
    try:
        sess = _get_svc(request).archive_session(session_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return sess


@generation_sessions_router.post("/api/v1/generation-sessions/{session_id}/restore", response_model=GenerationSessionResponse)
async def restore_generation_session(
    request: Request,
    session_id: str,
    body: SessionRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSessionResponse:
    try:
        sess = _get_svc(request).restore_session(session_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return sess


@generation_sessions_router.get("/api/v1/generation-sessions/{session_id}/messages", response_model=SessionMessageListResponse)
async def list_session_messages(
    request: Request,
    session_id: str,
    limit: int = Query(default=500, ge=1, le=500),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> SessionMessageListResponse:
    msgs = _get_svc(request).list_messages(session_id, limit=limit)
    if msgs is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return msgs


@generation_sessions_router.post("/api/v1/generation-sessions/{session_id}/context-preview", response_model=ContextPlanResult)
async def preview_session_context(
    request: Request,
    session_id: str,
    body: ContextPreviewRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ContextPlanResult:
    try:
        plan = _get_svc(request).preview_context(session_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)
    if plan is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    return plan


@generation_sessions_router.post("/api/v1/generation-sessions/{session_id}/generate")
async def generate_session_response_endpoint(
    request: Request,
    session_id: str,
    body: SessionGenerateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Submit a one-shot session response generation job."""
    db = _require_db(request)
    svc = _get_svc(request)
    sess = svc.get_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error": "Generation session not found"})
    if sess.status != "active":
        raise HTTPException(status_code=422, detail={"error": "Cannot generate in an archived session"})

    job_manager = getattr(request.app.state, "job_manager", None)
    if job_manager is None:
        raise HTTPException(status_code=503, detail={"error": "Job manager unavailable"})

    params = {
        "session_id": session_id,
        "db_path": str(db._config.db_path),
        "content": body.content,
        "expected_revision": body.expected_revision,
        "generation_preset_id": body.generation_preset_id,
        "prompt_template_id": body.prompt_template_id,
        "context_strategy": body.context_strategy,
        "recent_message_count": body.recent_message_count,
        "selected_message_ids": body.selected_message_ids,
    }
    try:
        job = job_manager.submit(
            client_request_id=f"session-gen-{uuid.uuid4()}",
            task_type="models.generate-session-response",
            task_version="1.0",
            parameters=params,
        )
        return {"job_id": job["job_id"], "session_id": session_id, "status": "queued"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": str(exc)})
