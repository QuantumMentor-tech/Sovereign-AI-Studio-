"""
Authenticated API routes for Phase 10 Step 59: User Profile and Long-Term Memory.
Strictly user-controlled cross-session memory; never exposes credentials, raw session logs,
or creates project/workspace memory, embeddings, or RAG.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.memory.long_term import (
    LongTermMemorySensitivityError,
    LongTermMemoryService,
    ProhibitedCategoryError,
    PromotionEligibilityError,
)

__all__ = ["long_term_memory_router"]
long_term_memory_router = APIRouter()


def _svc(request: Request) -> LongTermMemoryService:
    svc = getattr(request.app.state, "long_term_memory_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Long-term memory service unavailable.")
    return svc


class UpdateLongTermSettingsBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    enabled: Optional[bool] = None
    automatic_context_use: Optional[bool] = None
    suggestion_enabled: Optional[bool] = None
    default_budget_ratio: Optional[float] = Field(default=None, ge=0.0, le=0.25)
    default_expiration: Optional[str] = Field(default=None, min_length=1, max_length=40)


class CreateLongTermMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=200)
    statement: str = Field(min_length=1, max_length=4000)
    scope: str = Field(default="global", min_length=1, max_length=40)
    scope_target: Optional[str] = Field(default=None, max_length=120)
    structured_value: dict[str, Any] = Field(default_factory=dict)
    source_type: str = Field(default="manual", min_length=1, max_length=40)
    confidence: str = Field(default="medium", min_length=1, max_length=20)
    verification_state: str = Field(default="user-approved", min_length=1, max_length=40)
    sensitivity_category: Optional[str] = Field(default=None, max_length=40)
    context_eligibility: Optional[str] = Field(default=None, max_length=40)
    priority: int = Field(default=3, ge=1, le=5)
    expiration_policy: str = Field(default="never", min_length=1, max_length=40)
    custom_expires_at: Optional[str] = Field(default=None, max_length=80)


class UpdateLongTermMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    statement: Optional[str] = Field(default=None, min_length=1, max_length=4000)
    scope: Optional[str] = Field(default=None, min_length=1, max_length=40)
    scope_target: Optional[str] = Field(default=None, max_length=120)
    structured_value: Optional[dict[str, Any]] = None
    confidence: Optional[str] = Field(default=None, min_length=1, max_length=20)
    verification_state: Optional[str] = Field(default=None, min_length=1, max_length=40)
    sensitivity_category: Optional[str] = Field(default=None, max_length=40)
    context_eligibility: Optional[str] = Field(default=None, max_length=40)
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    expiration_policy: Optional[str] = Field(default=None, min_length=1, max_length=40)
    custom_expires_at: Optional[str] = Field(default=None, max_length=80)
    change_reason: str = Field(default="user_edit", max_length=200)


class RevisionActionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)


class DeleteAllBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    confirm_phrase: str = Field(min_length=1, max_length=80)


class PromoteFromSessionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    session_id: str = Field(min_length=1, max_length=120)
    session_memory_item_id: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    scope: str = Field(default="global", min_length=1, max_length=40)
    scope_target: Optional[str] = Field(default=None, max_length=120)
    title: Optional[str] = Field(default=None, max_length=200)
    statement: Optional[str] = Field(default=None, max_length=4000)
    context_eligibility: Optional[str] = Field(default=None, max_length=40)
    priority: int = Field(default=3, ge=1, le=5)
    expiration_policy: str = Field(default="never", min_length=1, max_length=40)
    custom_expires_at: Optional[str] = Field(default=None, max_length=80)
    approve: bool = True
    rejection_reason: Optional[str] = Field(default=None, max_length=500)


class ResolveConflictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resolution_state: str = Field(min_length=1, max_length=40)
    winning_memory_id: Optional[str] = Field(default=None, max_length=120)
    resolution_note: str = Field(default="", max_length=500)


class SelectContextBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    session_id: str = Field(min_length=1, max_length=120)
    context_window_tokens: int = Field(ge=128, le=2000000)
    execution_id: Optional[str] = Field(default=None, max_length=120)
    budget_ratio: Optional[float] = Field(default=None, ge=0.0, le=0.25)
    domain: Optional[str] = Field(default=None, max_length=120)
    agent_id: Optional[str] = Field(default=None, max_length=120)
    tool_category: Optional[str] = Field(default=None, max_length=120)
    include_manual_ids: list[str] = Field(default_factory=list, max_length=100)
    record_usage: bool = True


class ExportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    export_format: str = Field(default="json", min_length=1, max_length=20)


class ImportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_profile_id: str = Field(default="default", min_length=1, max_length=120)
    import_format: str = Field(default="json", min_length=1, max_length=20)
    content: str = Field(min_length=1, max_length=500000)


@long_term_memory_router.get("/api/v1/memory/long-term/settings")
async def get_long_term_settings(
    request: Request,
    user_profile_id: str = Query(default="default", min_length=1, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).get_settings(user_profile_id)


@long_term_memory_router.put("/api/v1/memory/long-term/settings")
async def update_long_term_settings(
    request: Request,
    body: UpdateLongTermSettingsBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    updates = {k: v for k, v in body.model_dump(exclude={"user_profile_id"}).items() if v is not None}
    return _svc(request).update_settings(body.user_profile_id, **updates)


@long_term_memory_router.get("/api/v1/memory/long-term/items")
async def list_long_term_items(
    request: Request,
    user_profile_id: str = Query(default="default", min_length=1, max_length=120),
    category: Optional[str] = Query(default=None, max_length=80),
    status: Optional[str] = Query(default=None, max_length=40),
    scope: Optional[str] = Query(default=None, max_length=40),
    search: Optional[str] = Query(default=None, max_length=200),
    include_deleted: bool = Query(default=False),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    items = _svc(request).list_items(
        user_profile_id,
        category=category,
        status=status,
        scope=scope,
        search=search,
        include_deleted=include_deleted,
    )
    return {"items": items, "count": len(items)}


@long_term_memory_router.post("/api/v1/memory/long-term/items")
async def create_long_term_item(
    request: Request,
    body: CreateLongTermMemoryBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_item(**body.model_dump())
    except (ProhibitedCategoryError, LongTermMemorySensitivityError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@long_term_memory_router.get("/api/v1/memory/long-term/items/{long_term_memory_id}")
async def get_long_term_item(
    request: Request,
    long_term_memory_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    item = _svc(request).get_item(long_term_memory_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Long-term memory not found.")
    return item


@long_term_memory_router.put("/api/v1/memory/long-term/items/{long_term_memory_id}")
async def update_long_term_item(
    request: Request,
    long_term_memory_id: str,
    body: UpdateLongTermMemoryBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    fields = {k: v for k, v in body.model_dump(exclude={"expected_revision", "change_reason"}).items() if v is not None}
    try:
        return _svc(request).update_item(
            long_term_memory_id,
            expected_revision=body.expected_revision,
            change_reason=body.change_reason,
            **fields,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ProhibitedCategoryError, LongTermMemorySensitivityError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        status_code = 409 if "Revision conflict" in str(exc) else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/items/{long_term_memory_id}/archive")
async def archive_long_term_item(
    request: Request,
    long_term_memory_id: str,
    body: RevisionActionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).archive_item(long_term_memory_id, expected_revision=body.expected_revision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/items/{long_term_memory_id}/restore")
async def restore_long_term_item(
    request: Request,
    long_term_memory_id: str,
    body: RevisionActionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).restore_item(long_term_memory_id, expected_revision=body.expected_revision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@long_term_memory_router.delete("/api/v1/memory/long-term/items/{long_term_memory_id}")
async def delete_long_term_item(
    request: Request,
    long_term_memory_id: str,
    expected_revision: Optional[int] = Query(default=None, ge=1),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).delete_item(long_term_memory_id, expected_revision=expected_revision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/delete-all")
async def delete_all_long_term_items(
    request: Request,
    body: DeleteAllBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    if body.confirm_phrase != "DELETE_ALL_LONG_TERM_MEMORY":
        raise HTTPException(status_code=400, detail="Explicit confirmation phrase is required.")
    return _svc(request).delete_all(body.user_profile_id)


@long_term_memory_router.get("/api/v1/memory/long-term/items/{long_term_memory_id}/revisions")
async def list_long_term_revisions(
    request: Request,
    long_term_memory_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    revs = _svc(request).list_revisions(long_term_memory_id)
    return {"revisions": revs, "count": len(revs)}


@long_term_memory_router.get("/api/v1/memory/long-term/items/{long_term_memory_id}/sources")
async def list_long_term_sources(
    request: Request,
    long_term_memory_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    sources = _svc(request).list_sources(long_term_memory_id)
    return {"sources": sources, "count": len(sources)}


@long_term_memory_router.post("/api/v1/memory/long-term/promote-from-session")
async def promote_from_session(
    request: Request,
    body: PromoteFromSessionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).promote_from_session(**body.model_dump())
    except (ProhibitedCategoryError, LongTermMemorySensitivityError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (PromotionEligibilityError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@long_term_memory_router.get("/api/v1/memory/long-term/promotions")
async def list_promotions(
    request: Request,
    user_profile_id: str = Query(default="default", min_length=1, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    promos = _svc(request).list_promotions(user_profile_id)
    return {"promotions": promos, "count": len(promos)}


@long_term_memory_router.get("/api/v1/memory/long-term/conflicts")
async def list_long_term_conflicts(
    request: Request,
    user_profile_id: str = Query(default="default", min_length=1, max_length=120),
    resolution_state: Optional[str] = Query(default=None, max_length=40),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    conflicts = _svc(request).list_conflicts(user_profile_id, resolution_state=resolution_state)
    return {"conflicts": conflicts, "count": len(conflicts)}


@long_term_memory_router.post("/api/v1/memory/long-term/conflicts/{conflict_id}/resolve")
async def resolve_long_term_conflict(
    request: Request,
    conflict_id: str,
    body: ResolveConflictBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).resolve_conflict(
            conflict_id,
            resolution_state=body.resolution_state,
            winning_memory_id=body.winning_memory_id,
            resolution_note=body.resolution_note,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/select-context")
async def select_long_term_context(
    request: Request,
    body: SelectContextBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).select_context(**body.model_dump())


@long_term_memory_router.get("/api/v1/memory/long-term/use-records")
async def list_use_records(
    request: Request,
    user_profile_id: Optional[str] = Query(default=None, max_length=120),
    session_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    records = _svc(request).list_use_records(user_profile_id=user_profile_id, session_id=session_id)
    return {"records": records, "count": len(records)}


@long_term_memory_router.post("/api/v1/memory/long-term/export")
async def export_long_term_memories(
    request: Request,
    body: ExportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).export_memories(body.user_profile_id, export_format=body.export_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/import/preview")
async def preview_long_term_import(
    request: Request,
    body: ImportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).preview_import(body.user_profile_id, content=body.content, import_format=body.import_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@long_term_memory_router.post("/api/v1/memory/long-term/import/commit")
async def commit_long_term_import(
    request: Request,
    body: ImportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).commit_import(body.user_profile_id, content=body.content, import_format=body.import_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
