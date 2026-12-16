"""
Authenticated API routes for Step 62: Retrieval Search, Profiles, Models, and Benchmarks.
No RAG answer-generation endpoint exists.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.retrieval import RetrievalPolicyError, RetrievalService

__all__ = ["retrieval_router"]
retrieval_router = APIRouter()


def _svc(request: Request) -> RetrievalService:
    svc = getattr(request.app.state, "retrieval_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Retrieval service unavailable.")
    return svc


class CreateEmbeddingProfileBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    embedding_model_id: str = Field(min_length=1, max_length=120)
    pooling_strategy: str = Field(default="mean-pooling", min_length=1, max_length=32)
    vector_dtype: str = Field(default="float32", min_length=1, max_length=16)
    normalize_vectors: bool = True
    batch_size: int = Field(default=16, ge=1, le=256)
    device_mode: str = Field(default="cpu", min_length=1, max_length=32)


class UpdateEmbeddingProfileBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pooling_strategy: Optional[str] = Field(default=None, min_length=1, max_length=32)
    batch_size: Optional[int] = Field(default=None, ge=1, le=256)
    status: Optional[str] = Field(default=None, min_length=1, max_length=32)


class SearchBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=1, max_length=2000)
    retrieval_mode: str = Field(default="hybrid", min_length=1, max_length=16)
    collection_ids: list[str] = Field(min_length=1, max_length=20)
    project_id: Optional[str] = Field(default=None, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    metadata_filters: Optional[dict[str, Any]] = None
    top_k: int = Field(default=10, ge=1, le=100)
    minimum_score: float = Field(default=0.0, ge=-1.0, le=1.0)
    include_snippets: bool = True
    timeout_seconds: int = Field(default=10, ge=1, le=30)


class RunBenchmarkBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    collection_id: str = Field(min_length=1, max_length=120)
    retrieval_mode: str = Field(default="hybrid", min_length=1, max_length=16)
    queries: list[dict[str, Any]] = Field(min_length=1, max_length=200)
    top_k: int = Field(default=10, ge=1, le=100)


@retrieval_router.get("/api/v1/retrieval/chunking-profiles")
async def list_chunking_profiles(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    profs = _svc(request).list_chunking_profiles()
    return {"profiles": profs, "count": len(profs)}


@retrieval_router.get("/api/v1/retrieval/embedding-models")
async def list_embedding_models(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    models = _svc(request).list_embedding_models()
    return {"models": models, "count": len(models)}


@retrieval_router.post("/api/v1/retrieval/embedding-models/{model_id}/validate")
async def validate_embedding_model(
    request: Request,
    model_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).validate_embedding_model(model_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@retrieval_router.get("/api/v1/retrieval/embedding-profiles")
async def list_embedding_profiles(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    profs = _svc(request).list_embedding_profiles()
    return {"profiles": profs, "count": len(profs)}


@retrieval_router.post("/api/v1/retrieval/embedding-profiles")
async def create_embedding_profile(
    request: Request,
    body: CreateEmbeddingProfileBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_embedding_profile(**body.model_dump())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RetrievalPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_router.patch("/api/v1/retrieval/embedding-profiles/{profile_id}")
async def update_embedding_profile(
    request: Request,
    profile_id: str,
    body: UpdateEmbeddingProfileBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    try:
        return _svc(request).update_embedding_profile(profile_id, **fields)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@retrieval_router.post("/api/v1/retrieval/search")
async def search_retrieval(
    request: Request,
    body: SearchBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).search(**body.model_dump())
    except RetrievalPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_router.get("/api/v1/retrieval/hybrid-profiles")
async def list_hybrid_profiles(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    profs = _svc(request).list_hybrid_profiles()
    return {"profiles": profs, "count": len(profs)}


@retrieval_router.get("/api/v1/retrieval/benchmarks")
async def list_benchmarks(
    request: Request,
    collection_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    items = _svc(request).list_benchmarks(collection_id=collection_id)
    return {"benchmarks": items, "count": len(items)}


@retrieval_router.post("/api/v1/retrieval/benchmarks")
async def run_benchmark(
    request: Request,
    body: RunBenchmarkBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).run_benchmark(**body.model_dump())
    except RetrievalPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@retrieval_router.get("/api/v1/retrieval/benchmarks/{benchmark_id}")
async def get_benchmark(
    request: Request,
    benchmark_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    b = _svc(request).get_benchmark(benchmark_id)
    if b is None:
        raise HTTPException(status_code=404, detail="Benchmark not found.")
    return b
