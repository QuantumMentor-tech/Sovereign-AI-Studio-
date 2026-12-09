"""
Prompt template API endpoints — Step 35.
All endpoints require authentication. Never logs template content.
"""
from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.prompts.models import (
    PromptTemplateCreate,
    PromptTemplateListResponse,
    PromptTemplateResponse,
    PromptTemplateRevisionAction,
    PromptTemplateUpdate,
)
from sovereign_backend.prompts.service import PromptTemplateService

__all__ = ["prompt_templates_router"]
prompt_templates_router = APIRouter()


def _require_db(request: Request):
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope("database_unavailable", "Database not available.", request_id=req_id).model_dump(),
        )
    return db


def _get_svc(request: Request) -> PromptTemplateService:
    db = _require_db(request)
    return PromptTemplateService(db._config.db_path, db._config.busy_timeout_ms)


def _raise_domain_error(exc: ValueError) -> None:
    msg = str(exc)
    if "not found" in msg.lower():
        raise HTTPException(status_code=404, detail={"error": msg}) from exc
    if "revision conflict" in msg.lower():
        raise HTTPException(status_code=409, detail={"error": msg}) from exc
    raise HTTPException(status_code=422, detail={"error": msg}) from exc


@prompt_templates_router.get("/api/v1/prompt-templates", response_model=PromptTemplateListResponse)
async def list_prompt_templates(
    request: Request,
    project_id: Optional[str] = Query(default=None),
    workspace_id: Optional[str] = Query(default=None),
    template_kind: Optional[str] = Query(default=None),
    include_archived: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateListResponse:
    return _get_svc(request).list_templates(
        project_id=project_id,
        workspace_id=workspace_id,
        template_kind=template_kind,
        include_archived=include_archived,
        limit=limit,
    )


@prompt_templates_router.post("/api/v1/prompt-templates", response_model=PromptTemplateResponse, status_code=201)
async def create_prompt_template(
    request: Request,
    body: PromptTemplateCreate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateResponse:
    try:
        return _get_svc(request).create_template(body)
    except ValueError as exc:
        _raise_domain_error(exc)


@prompt_templates_router.get("/api/v1/prompt-templates/{template_id}", response_model=PromptTemplateResponse)
async def get_prompt_template(
    request: Request,
    template_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateResponse:
    tpl = _get_svc(request).get_template(template_id)
    if tpl is None:
        raise HTTPException(status_code=404, detail={"error": "Prompt template not found"})
    return tpl


@prompt_templates_router.patch("/api/v1/prompt-templates/{template_id}", response_model=PromptTemplateResponse)
async def update_prompt_template(
    request: Request,
    template_id: str,
    body: PromptTemplateUpdate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateResponse:
    try:
        tpl = _get_svc(request).update_template(template_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)
    if tpl is None:
        raise HTTPException(status_code=404, detail={"error": "Prompt template not found"})
    return tpl


@prompt_templates_router.post("/api/v1/prompt-templates/{template_id}/archive", response_model=PromptTemplateResponse)
async def archive_prompt_template(
    request: Request,
    template_id: str,
    body: PromptTemplateRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateResponse:
    try:
        tpl = _get_svc(request).archive_template(template_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if tpl is None:
        raise HTTPException(status_code=404, detail={"error": "Prompt template not found"})
    return tpl


@prompt_templates_router.post("/api/v1/prompt-templates/{template_id}/restore", response_model=PromptTemplateResponse)
async def restore_prompt_template(
    request: Request,
    template_id: str,
    body: PromptTemplateRevisionAction,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PromptTemplateResponse:
    try:
        tpl = _get_svc(request).restore_template(template_id, body.expected_revision)
    except ValueError as exc:
        _raise_domain_error(exc)
    if tpl is None:
        raise HTTPException(status_code=404, detail={"error": "Prompt template not found"})
    return tpl
