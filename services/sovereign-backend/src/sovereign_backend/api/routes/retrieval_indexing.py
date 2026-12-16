"""
Authenticated API routes for Step 62: Retrieval Indexing, Rebuild, and Index Jobs.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.retrieval import RetrievalPolicyError, RetrievalService

__all__ = ["retrieval_indexing_router"]
retrieval_indexing_router = APIRouter()


def _svc(request: Request) -> RetrievalService:
    svc = getattr(request.app.state, "retrieval_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Retrieval service unavailable.")
    return svc


class IndexCollectionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chunking_profile_id: str = Field(default="default-500", min_length=1, max_length=120)
    embedding_profile_id: Optional[str] = Field(default=None, max_length=120)
    simulate_cancel: bool = False


@retrieval_indexing_router.get("/api/v1/retrieval/collections/{collection_id}/index-state")
async def get_collection_index_state(
    request: Request,
    collection_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).get_collection_index_state(collection_id)


@retrieval_indexing_router.post("/api/v1/retrieval/collections/{collection_id}/index")
async def index_collection(
    request: Request,
    collection_id: str,
    body: IndexCollectionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).index_collection(collection_id, **body.model_dump(), rebuild=False)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RetrievalPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_indexing_router.post("/api/v1/retrieval/collections/{collection_id}/rebuild")
async def rebuild_collection(
    request: Request,
    collection_id: str,
    body: IndexCollectionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).index_collection(collection_id, **body.model_dump(), rebuild=True)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RetrievalPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_indexing_router.post("/api/v1/retrieval/index-jobs/{job_id}/cancel")
async def cancel_index_job(
    request: Request,
    job_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).cancel_index_job(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_indexing_router.get("/api/v1/retrieval/index-jobs")
async def list_index_jobs(
    request: Request,
    collection_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    jobs = _svc(request).list_index_jobs(collection_id=collection_id)
    return {"jobs": jobs, "count": len(jobs)}


@retrieval_indexing_router.get("/api/v1/retrieval/index-jobs/{job_id}")
async def get_index_job(
    request: Request,
    job_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    job = _svc(request).get_index_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Index job not found.")
    return job
