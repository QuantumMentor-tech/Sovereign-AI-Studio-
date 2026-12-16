"""
Authenticated API routes for Step 61: Knowledge Collections & Sources.
No retrieval search endpoint exists until Step 62.
"""
from __future__ import annotations

import base64
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.knowledge import (
    CollectionOwnershipError,
    KnowledgeService,
    SourceValidationError,
)

__all__ = ["knowledge_collections_router"]
knowledge_collections_router = APIRouter()


def _svc(request: Request) -> KnowledgeService:
    svc = getattr(request.app.state, "knowledge_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Knowledge service unavailable.")
    return svc


class CreateCollectionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    scope: str = Field(default="project", min_length=1, max_length=32)
    project_id: Optional[str] = Field(default=None, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)


class UpdateCollectionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    description: Optional[str] = Field(default=None, max_length=2000)


class DeleteCollectionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirm: bool = False


class RegisterSourceBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_type: str = Field(min_length=1, max_length=64)
    safe_name: str = Field(min_length=1, max_length=260)
    content_base64: Optional[str] = None
    manual_text: Optional[str] = None
    declared_format: Optional[str] = Field(default=None, max_length=32)
    source_ref_token: Optional[str] = Field(default=None, max_length=120)


def _decode_source_bytes(content_base64: str | None, manual_text: str | None) -> bytes:
    if content_base64 is not None:
        return base64.b64decode(content_base64.encode("ascii"))
    if manual_text is not None:
        return manual_text.encode("utf-8")
    raise ValueError("Either content_base64 or manual_text must be provided.")


@knowledge_collections_router.get("/api/v1/knowledge/collections")
async def list_collections(
    request: Request,
    project_id: Optional[str] = Query(default=None, max_length=120),
    scope: Optional[str] = Query(default=None, max_length=32),
    status: Optional[str] = Query(default=None, max_length=32),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    cols = _svc(request).list_collections(project_id=project_id, scope=scope, status=status)
    return {"collections": cols, "count": len(cols)}


@knowledge_collections_router.post("/api/v1/knowledge/collections")
async def create_collection(
    request: Request,
    body: CreateCollectionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_collection(**body.model_dump())
    except CollectionOwnershipError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_collections_router.get("/api/v1/knowledge/collections/{collection_id}")
async def get_collection(
    request: Request,
    collection_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    col = _svc(request).get_collection(collection_id)
    if col is None:
        raise HTTPException(status_code=404, detail="Knowledge collection not found.")
    return col


@knowledge_collections_router.patch("/api/v1/knowledge/collections/{collection_id}")
async def update_collection(
    request: Request,
    collection_id: str,
    body: UpdateCollectionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    try:
        return _svc(request).update_collection(collection_id, **fields)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_collections_router.post("/api/v1/knowledge/collections/{collection_id}/archive")
async def archive_collection(
    request: Request,
    collection_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).archive_collection(collection_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@knowledge_collections_router.post("/api/v1/knowledge/collections/{collection_id}/restore")
async def restore_collection(
    request: Request,
    collection_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).restore_collection(collection_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@knowledge_collections_router.post("/api/v1/knowledge/collections/{collection_id}/delete")
async def delete_collection(
    request: Request,
    collection_id: str,
    body: DeleteCollectionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).delete_collection(collection_id, confirm=body.confirm)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_collections_router.get("/api/v1/knowledge/collections/{collection_id}/sources")
async def list_collection_sources(
    request: Request,
    collection_id: str,
    status: Optional[str] = Query(default=None, max_length=32),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    sources = _svc(request).list_sources(collection_id, status=status)
    return {"sources": sources, "count": len(sources)}


@knowledge_collections_router.post("/api/v1/knowledge/collections/{collection_id}/sources/register")
async def register_collection_source(
    request: Request,
    collection_id: str,
    body: RegisterSourceBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        raw = _decode_source_bytes(body.content_base64, body.manual_text)
        return _svc(request).register_source(
            collection_id=collection_id,
            source_type=body.source_type,
            safe_name=body.safe_name,
            content_bytes=raw,
            declared_format=body.declared_format,
            source_ref_token=body.source_ref_token,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (SourceValidationError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@knowledge_collections_router.post("/api/v1/knowledge/collections/{collection_id}/export")
async def export_collection(
    request: Request,
    collection_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).export_collection(collection_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
