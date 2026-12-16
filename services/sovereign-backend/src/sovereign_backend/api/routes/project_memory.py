"""
Authenticated API routes for Phase 10 Step 60: Project and Workspace Memory.
Strictly scoped to project_id; never leaks across projects or workspaces.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.memory.project import (
    ImmutableDecisionError,
    OwnershipValidationError,
    ProjectMemorySafetyError,
    ProjectMemoryService,
    ProjectPromotionError,
)

__all__ = ["project_memory_router"]
project_memory_router = APIRouter()


def _svc(request: Request) -> ProjectMemoryService:
    svc = getattr(request.app.state, "project_memory_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Project memory service unavailable.")
    return svc


class UpdateProjectMemorySettingsBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: Optional[bool] = None
    automatic_context_use: Optional[bool] = None
    project_budget_ratio: Optional[float] = Field(default=None, ge=0.0, le=0.20)
    combined_budget_ratio: Optional[float] = Field(default=None, ge=0.0, le=0.30)
    archived: Optional[bool] = None


class CreateProjectMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope_type: str = Field(default="project", min_length=1, max_length=32)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    repository_id: Optional[str] = Field(default=None, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=200)
    safe_summary: str = Field(min_length=1, max_length=4000)
    structured_value: dict[str, Any] = Field(default_factory=dict)
    source_type: str = Field(default="manual", min_length=1, max_length=40)
    source_references: list[str] = Field(default_factory=list, max_length=50)
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    context_eligibility: Optional[str] = Field(default=None, max_length=40)
    confidence: str = Field(default="medium", min_length=1, max_length=20)
    expires_at: Optional[str] = Field(default=None, max_length=80)
    workspace_root_revoked: bool = False


class UpdateProjectMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    safe_summary: Optional[str] = Field(default=None, min_length=1, max_length=4000)
    structured_value: Optional[dict[str, Any]] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    context_eligibility: Optional[str] = Field(default=None, max_length=40)
    confidence: Optional[str] = Field(default=None, min_length=1, max_length=20)
    status: Optional[str] = Field(default=None, min_length=1, max_length=40)
    expires_at: Optional[str] = Field(default=None, max_length=80)
    change_reason: str = Field(default="user_edit", max_length=200)
    workspace_root_revoked: bool = False


class DeleteProjectMemoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)


class CreatePromotionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: str = Field(min_length=1, max_length=120)
    session_memory_item_id: str = Field(min_length=1, max_length=120)
    proposed_category: str = Field(min_length=1, max_length=80)
    scope_type: str = Field(default="project", min_length=1, max_length=32)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    repository_id: Optional[str] = Field(default=None, max_length=120)
    proposed_title: Optional[str] = Field(default=None, max_length=200)
    proposed_summary: Optional[str] = Field(default=None, max_length=4000)


class RejectPromotionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(default="rejected_by_user", max_length=500)


class CreateDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope_type: str = Field(default="project", min_length=1, max_length=32)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    repository_id: Optional[str] = Field(default=None, max_length=120)
    title: str = Field(min_length=1, max_length=200)
    status: str = Field(default="proposed", min_length=1, max_length=32)
    context: str = Field(min_length=1, max_length=4000)
    decision: str = Field(min_length=1, max_length=4000)
    consequences: str = Field(default="", max_length=4000)
    alternatives: list[str] = Field(default_factory=list, max_length=20)
    related_artifacts: list[str] = Field(default_factory=list, max_length=50)
    related_repositories: list[str] = Field(default_factory=list, max_length=20)


class UpdateDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    status: Optional[str] = Field(default=None, min_length=1, max_length=32)
    context: Optional[str] = Field(default=None, min_length=1, max_length=4000)
    decision: Optional[str] = Field(default=None, min_length=1, max_length=4000)
    consequences: Optional[str] = Field(default=None, max_length=4000)


class ResolveConflictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resolution_state: str = Field(min_length=1, max_length=40)
    winning_memory_id: Optional[str] = Field(default=None, max_length=120)
    resolution_note: str = Field(default="", max_length=500)


class StalenessCheckBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revoked_workspace_ids: list[str] = Field(default_factory=list, max_length=50)
    current_head_commit: Optional[str] = Field(default=None, max_length=120)
    existing_relative_paths: Optional[list[str]] = None
    available_command_profiles: Optional[list[str]] = None
    artifact_revisions: Optional[dict[str, int]] = None
    unavailable_artifact_ids: list[str] = Field(default_factory=list, max_length=100)


class ContextPreviewBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    context_window_tokens: int = Field(ge=128, le=2000000)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    repository_id: Optional[str] = Field(default=None, max_length=120)
    archived_workspace_ids: list[str] = Field(default_factory=list, max_length=50)
    task_categories: Optional[list[str]] = None
    include_manual_ids: list[str] = Field(default_factory=list, max_length=100)
    user_memory_tokens_used: int = Field(default=0, ge=0)
    session_id: Optional[str] = Field(default=None, max_length=120)
    task_request_id: Optional[str] = Field(default=None, max_length=120)
    agent_id: Optional[str] = Field(default=None, max_length=120)
    skill_id: Optional[str] = Field(default=None, max_length=120)
    record_usage: bool = False


class ExportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    export_format: str = Field(default="json", min_length=1, max_length=20)


class ImportBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    import_format: str = Field(default="json", min_length=1, max_length=20)
    content: str = Field(min_length=1, max_length=500000)
    workspace_map: dict[str, str] = Field(default_factory=dict)
    repository_map: dict[str, str] = Field(default_factory=dict)


@project_memory_router.get("/api/v1/projects/{project_id}/memory/settings")
async def get_project_memory_settings(
    request: Request,
    project_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).get_settings(project_id)


@project_memory_router.put("/api/v1/projects/{project_id}/memory/settings")
async def update_project_memory_settings(
    request: Request,
    project_id: str,
    body: UpdateProjectMemorySettingsBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return _svc(request).update_settings(project_id, **updates)


@project_memory_router.get("/api/v1/projects/{project_id}/memory/items")
async def list_project_memory_items(
    request: Request,
    project_id: str,
    scope_type: Optional[str] = Query(default=None, max_length=32),
    workspace_id: Optional[str] = Query(default=None, max_length=120),
    repository_id: Optional[str] = Query(default=None, max_length=120),
    category: Optional[str] = Query(default=None, max_length=80),
    status: Optional[str] = Query(default=None, max_length=40),
    include_deleted: bool = Query(default=False),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    items = _svc(request).list_items(
        project_id,
        scope_type=scope_type,
        workspace_id=workspace_id,
        repository_id=repository_id,
        category=category,
        status=status,
        include_deleted=include_deleted,
    )
    return {"items": items, "count": len(items)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/items")
async def create_project_memory_item(
    request: Request,
    project_id: str,
    body: CreateProjectMemoryBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_item(project_id=project_id, **body.model_dump())
    except (OwnershipValidationError, ProjectMemorySafetyError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.get("/api/v1/projects/{project_id}/memory/items/{memory_id}")
async def get_project_memory_item(
    request: Request,
    project_id: str,
    memory_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    item = _svc(request).get_item(project_id, memory_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Project memory not found.")
    return item


@project_memory_router.patch("/api/v1/projects/{project_id}/memory/items/{memory_id}")
async def update_project_memory_item(
    request: Request,
    project_id: str,
    memory_id: str,
    body: UpdateProjectMemoryBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    fields = {
        k: v
        for k, v in body.model_dump(exclude={"expected_revision", "change_reason", "workspace_root_revoked"}).items()
        if v is not None
    }
    try:
        return _svc(request).update_item(
            project_id,
            memory_id,
            expected_revision=body.expected_revision,
            change_reason=body.change_reason,
            workspace_root_revoked=body.workspace_root_revoked,
            **fields,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (OwnershipValidationError, ProjectMemorySafetyError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        code = 409 if "Revision conflict" in str(exc) else 400
        raise HTTPException(status_code=code, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/items/{memory_id}/delete")
async def delete_project_memory_item(
    request: Request,
    project_id: str,
    memory_id: str,
    body: DeleteProjectMemoryBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).delete_item(project_id, memory_id, expected_revision=body.expected_revision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/promotions")
async def create_project_promotion(
    request: Request,
    project_id: str,
    body: CreatePromotionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_promotion(project_id=project_id, **body.model_dump())
    except (OwnershipValidationError, ProjectMemorySafetyError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ProjectPromotionError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.get("/api/v1/projects/{project_id}/memory/promotions")
async def list_project_promotions(
    request: Request,
    project_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    promos = _svc(request).list_promotions(project_id)
    return {"promotions": promos, "count": len(promos)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/promotions/{promotion_id}/approve")
async def approve_project_promotion(
    request: Request,
    project_id: str,
    promotion_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).approve_promotion(project_id, promotion_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/promotions/{promotion_id}/reject")
async def reject_project_promotion(
    request: Request,
    project_id: str,
    promotion_id: str,
    body: RejectPromotionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).reject_promotion(project_id, promotion_id, reason=body.reason)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@project_memory_router.get("/api/v1/projects/{project_id}/memory/decisions")
async def list_project_decisions(
    request: Request,
    project_id: str,
    status: Optional[str] = Query(default=None, max_length=32),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    decisions = _svc(request).list_decisions(project_id, status=status)
    return {"decisions": decisions, "count": len(decisions)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/decisions")
async def create_project_decision(
    request: Request,
    project_id: str,
    body: CreateDecisionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_decision(project_id=project_id, **body.model_dump())
    except (OwnershipValidationError, ProjectMemorySafetyError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.patch("/api/v1/projects/{project_id}/memory/decisions/{decision_id}")
async def update_project_decision(
    request: Request,
    project_id: str,
    decision_id: str,
    body: UpdateDecisionBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    try:
        return _svc(request).update_decision(project_id, decision_id, **fields)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ImmutableDecisionError, ProjectMemorySafetyError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.get("/api/v1/projects/{project_id}/memory/conflicts")
async def list_project_conflicts(
    request: Request,
    project_id: str,
    resolution_state: Optional[str] = Query(default=None, max_length=40),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    conflicts = _svc(request).list_conflicts(project_id, resolution_state=resolution_state)
    return {"conflicts": conflicts, "count": len(conflicts)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/conflicts/{conflict_id}/resolve")
async def resolve_project_conflict(
    request: Request,
    project_id: str,
    conflict_id: str,
    body: ResolveConflictBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).resolve_conflict(
            project_id,
            conflict_id,
            resolution_state=body.resolution_state,
            winning_memory_id=body.winning_memory_id,
            resolution_note=body.resolution_note,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/staleness/check")
async def check_project_staleness(
    request: Request,
    project_id: str,
    body: StalenessCheckBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    checks = _svc(request).check_staleness(project_id, **body.model_dump())
    return {"checks": checks, "count": len(checks)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/context-preview")
async def preview_project_context(
    request: Request,
    project_id: str,
    body: ContextPreviewBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).preview_context(project_id=project_id, **body.model_dump())


@project_memory_router.get("/api/v1/projects/{project_id}/memory/use-records")
async def list_project_use_records(
    request: Request,
    project_id: str,
    session_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    records = _svc(request).list_use_records(project_id, session_id=session_id)
    return {"records": records, "count": len(records)}


@project_memory_router.post("/api/v1/projects/{project_id}/memory/export")
async def export_project_memory(
    request: Request,
    project_id: str,
    body: ExportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).export_project_memory(project_id, export_format=body.export_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/import/preview")
async def preview_project_import(
    request: Request,
    project_id: str,
    body: ImportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).preview_import(
            project_id,
            content=body.content,
            import_format=body.import_format,
            workspace_map=body.workspace_map,
            repository_map=body.repository_map,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@project_memory_router.post("/api/v1/projects/{project_id}/memory/import/apply")
async def apply_project_import(
    request: Request,
    project_id: str,
    body: ImportBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).apply_import(
            project_id,
            content=body.content,
            import_format=body.import_format,
            workspace_map=body.workspace_map,
            repository_map=body.repository_map,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
