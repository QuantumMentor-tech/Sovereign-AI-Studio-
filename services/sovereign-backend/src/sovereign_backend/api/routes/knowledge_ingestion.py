"""
Authenticated API routes for Step 61: Knowledge Source Ingestion, Revisions,
Sections, Tables, and Ingestion Jobs.
"""
from __future__ import annotations

import base64
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.knowledge import KnowledgeService, SourceValidationError

__all__ = ["knowledge_ingestion_router"]
knowledge_ingestion_router = APIRouter()


def _svc(request: Request) -> KnowledgeService:
    svc = getattr(request.app.state, "knowledge_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Knowledge service unavailable.")
    return svc


class SourceBytesBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content_base64: Optional[str] = None
    manual_text: Optional[str] = None
    simulate_cancel: bool = False


def _decode(body: SourceBytesBody) -> bytes:
    if body.content_base64 is not None:
        return base64.b64decode(body.content_base64.encode("ascii"))
    if body.manual_text is not None:
        return body.manual_text.encode("utf-8")
    raise ValueError("Either content_base64 or manual_text must be provided.")


@knowledge_ingestion_router.get("/api/v1/knowledge/sources/{source_id}")
async def get_source(
    request: Request,
    source_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    src = _svc(request).get_source(source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="Knowledge source not found.")
    return src


@knowledge_ingestion_router.post("/api/v1/knowledge/sources/{source_id}/validate")
async def validate_source(
    request: Request,
    source_id: str,
    body: SourceBytesBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).validate_source(source_id, content_bytes=_decode(body))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_ingestion_router.post("/api/v1/knowledge/sources/{source_id}/ingest")
async def ingest_source(
    request: Request,
    source_id: str,
    body: SourceBytesBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).ingest_source(
            source_id,
            content_bytes=_decode(body),
            simulate_cancel=body.simulate_cancel,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (SourceValidationError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_ingestion_router.post("/api/v1/knowledge/sources/{source_id}/reingest")
async def reingest_source(
    request: Request,
    source_id: str,
    body: SourceBytesBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).reingest_source(source_id, content_bytes=_decode(body))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (SourceValidationError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_ingestion_router.post("/api/v1/knowledge/sources/{source_id}/remove")
async def remove_source(
    request: Request,
    source_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).remove_source(source_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@knowledge_ingestion_router.get("/api/v1/knowledge/sources/{source_id}/revisions")
async def list_source_revisions(
    request: Request,
    source_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    revs = _svc(request).list_revisions(source_id)
    return {"revisions": revs, "count": len(revs)}


@knowledge_ingestion_router.get("/api/v1/knowledge/revisions/{revision_id}")
async def get_revision(
    request: Request,
    revision_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    rev = _svc(request).get_revision(revision_id)
    if rev is None:
        raise HTTPException(status_code=404, detail="Source revision not found.")
    return rev


@knowledge_ingestion_router.get("/api/v1/knowledge/revisions/{revision_id}/sections")
async def list_revision_sections(
    request: Request,
    revision_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    secs = _svc(request).list_sections(revision_id)
    return {"sections": secs, "count": len(secs)}


@knowledge_ingestion_router.get("/api/v1/knowledge/revisions/{revision_id}/tables")
async def list_revision_tables(
    request: Request,
    revision_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    tbls = _svc(request).list_tables(revision_id)
    return {"tables": tbls, "count": len(tbls)}


@knowledge_ingestion_router.get("/api/v1/knowledge/ingestion/jobs")
async def list_ingestion_jobs(
    request: Request,
    collection_id: Optional[str] = Query(default=None, max_length=120),
    state: Optional[str] = Query(default=None, max_length=32),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    jobs = _svc(request).list_jobs(collection_id=collection_id, state=state)
    return {"jobs": jobs, "count": len(jobs)}


@knowledge_ingestion_router.get("/api/v1/knowledge/ingestion/jobs/{job_id}")
async def get_ingestion_job(
    request: Request,
    job_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    job = _svc(request).get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Ingestion job not found.")
    return job


@knowledge_ingestion_router.post("/api/v1/knowledge/ingestion/jobs/{job_id}/cancel")
async def cancel_ingestion_job(
    request: Request,
    job_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).cancel_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
