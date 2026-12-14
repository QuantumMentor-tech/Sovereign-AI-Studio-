"""
Authenticated API routes for Phase 9 Step 55: Research Tools.
Source sets, sources, bounded evidence excerpts, citations, and source comparison.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.research_tools import ResearchToolsService

__all__ = ["research_tools_router"]
research_tools_router = APIRouter()


class CreateSourceSetBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(default="", max_length=2000)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    task_request_id: Optional[str] = Field(default=None, max_length=120)
    plan_id: Optional[str] = Field(default=None, max_length=120)


class ArchiveSourceSetBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> ResearchToolsService:
    svc = getattr(request.app.state, "research_tools_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "research_tools_unavailable",
                "message": "Research tools service is not initialized.",
            },
        )
    return svc


@research_tools_router.get("/api/v1/research/source-sets")
async def list_source_sets(
    request: Request,
    project_id: Optional[str] = Query(default=None, max_length=120),
    status: Optional[str] = Query(default=None, max_length=40),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    items = svc.repo.list_source_sets(project_id=project_id, status=status)
    return {"source_sets": [s.to_sanitized_dict() for s in items]}


@research_tools_router.post("/api/v1/research/source-sets")
async def create_source_set(
    body: CreateSourceSetBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        rec = svc.create_source_set(
            project_id=body.project_id,
            title=body.title,
            description=body.description,
            workspace_id=body.workspace_id,
            task_request_id=body.task_request_id,
            plan_id=body.plan_id,
        )
        return {"source_set": rec.to_sanitized_dict()}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "source_set_invalid", "message": str(exc)})


@research_tools_router.get("/api/v1/research/source-sets/{source_set_id}")
async def get_source_set(
    source_set_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    rec = svc.repo.get_source_set(source_set_id)
    if rec is None:
        raise HTTPException(status_code=404, detail={"error_code": "source_set_not_found", "message": "Source set not found."})
    return {"source_set": rec.to_sanitized_dict()}


@research_tools_router.post("/api/v1/research/source-sets/{source_set_id}/archive")
async def archive_source_set(
    source_set_id: str,
    body: ArchiveSourceSetBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        rec = svc.archive_source_set(source_set_id, expected_revision=body.expected_revision)
        return {"source_set": rec.to_sanitized_dict()}
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "source_set_conflict", "message": str(exc)})


@research_tools_router.get("/api/v1/research/source-sets/{source_set_id}/sources")
async def list_sources(
    source_set_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    items = svc.repo.list_sources(source_set_id)
    return {"sources": [s.to_sanitized_dict() for s in items]}


@research_tools_router.get("/api/v1/research/sources/{source_id}")
async def get_source(
    source_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    src = svc.repo.get_source(source_id)
    if src is None:
        raise HTTPException(status_code=404, detail={"error_code": "source_not_found", "message": "Source not found."})
    return {"source": src.to_sanitized_dict()}


@research_tools_router.get("/api/v1/research/sources/{source_id}/evidence")
async def list_source_evidence(
    source_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    items = svc.repo.list_evidence_for_source(source_id)
    return {"evidence": [e.to_sanitized_dict() for e in items]}


@research_tools_router.get("/api/v1/research/source-sets/{source_set_id}/citations")
async def list_citations(
    source_set_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    items = svc.list_citations(source_set_id)
    return {"citations": [c.to_sanitized_dict() for c in items]}


@research_tools_router.get("/api/v1/research/source-sets/{source_set_id}/comparison")
async def get_comparison(
    source_set_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    comp = svc.repo.get_latest_comparison(source_set_id)
    return {"comparison": comp}
