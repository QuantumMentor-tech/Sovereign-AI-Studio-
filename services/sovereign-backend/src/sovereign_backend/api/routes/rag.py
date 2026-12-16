"""
Authenticated API routes for Phase 10 Step 63:
RAG Context Assembly, Citations, and Memory Controls.
Never exposes raw system prompts or provider credentials.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.rag import RagPolicyError, RagService

__all__ = ["rag_router"]
rag_router = APIRouter()


def _svc(request: Request) -> RagService:
    svc = getattr(request.app.state, "rag_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="RAG service unavailable.")
    return svc


class UpdateRagSettingsBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    default_rag_mode: Optional[str] = Field(default=None, min_length=1, max_length=40)
    allow_query_rewriting: Optional[bool] = None
    allow_external_transfer: Optional[bool] = None
    max_evidence_budget_ratio: Optional[float] = Field(default=None, ge=0.10, le=0.60)


class RagContextPreviewBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_query: str = Field(min_length=1, max_length=2000)
    rag_mode: str = Field(default="manual", min_length=1, max_length=40)
    retrieval_mode: str = Field(default="hybrid", min_length=1, max_length=16)
    session_id: Optional[str] = Field(default=None, max_length=120)
    project_id: Optional[str] = Field(default=None, max_length=120)
    workspace_id: Optional[str] = Field(default=None, max_length=120)
    selected_collection_ids: list[str] = Field(default_factory=list, max_length=20)
    blocked_collection_ids: list[str] = Field(default_factory=list, max_length=20)
    selected_source_ids: list[str] = Field(default_factory=list, max_length=100)
    blocked_source_ids: list[str] = Field(default_factory=list, max_length=100)
    require_current_only: bool = False
    disable_memory: bool = False
    include_session_memory: bool = True
    include_long_term_memory: bool = True
    include_project_memory: bool = True
    selected_memory_ids: list[str] = Field(default_factory=list, max_length=100)
    excluded_memory_ids: list[str] = Field(default_factory=list, max_length=100)
    top_k: int = Field(default=20, ge=1, le=100)
    maximum_sources: int = Field(default=3, ge=1, le=20)
    maximum_evidence_blocks: int = Field(default=8, ge=1, le=30)
    context_window_tokens: int = Field(default=4096, ge=256, le=2000000)


class CreateRagRunBody(RagContextPreviewBody):
    task_request_id: Optional[str] = Field(default=None, max_length=120)
    target_kind: str = Field(default="local", min_length=1, max_length=32)
    target_id: str = Field(default="local-grounded", min_length=1, max_length=120)
    allow_external_transfer: bool = False
    simulate_cancel: bool = False


class ApproveExternalTransferBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_evidence_digest: str = Field(min_length=1, max_length=128)


class ExportEvidenceBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    export_format: str = Field(default="json", min_length=1, max_length=20)


@rag_router.get("/api/v1/rag/settings")
async def get_rag_settings(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return _svc(request).get_settings()


@rag_router.put("/api/v1/rag/settings")
async def update_rag_settings(
    request: Request,
    body: UpdateRagSettingsBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return _svc(request).update_settings(**updates)


@rag_router.post("/api/v1/rag/context-preview")
async def preview_rag_context(
    request: Request,
    body: RagContextPreviewBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).preview_context(**body.model_dump())
    except (RagPolicyError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@rag_router.post("/api/v1/rag/runs")
async def create_rag_run(
    request: Request,
    body: CreateRagRunBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).create_run(**body.model_dump())
    except (RagPolicyError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@rag_router.get("/api/v1/rag/runs")
async def list_rag_runs(
    request: Request,
    session_id: Optional[str] = Query(default=None, max_length=120),
    project_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    runs = _svc(request).list_runs(session_id=session_id, project_id=project_id)
    return {"runs": runs, "count": len(runs)}


@rag_router.get("/api/v1/rag/runs/{rag_run_id}")
async def get_rag_run(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    run = _svc(request).get_run(rag_run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="RAG run not found.")
    return run


@rag_router.post("/api/v1/rag/runs/{rag_run_id}/cancel")
async def cancel_rag_run(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).cancel_run(rag_run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@rag_router.get("/api/v1/rag/runs/{rag_run_id}/evidence")
async def get_rag_evidence(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    ev = _svc(request).get_evidence(rag_run_id)
    return {"evidence": ev, "count": len(ev)}


@rag_router.get("/api/v1/rag/runs/{rag_run_id}/context")
async def get_rag_context(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    blocks = _svc(request).get_context(rag_run_id)
    return {"context_blocks": blocks, "count": len(blocks)}


@rag_router.get("/api/v1/rag/runs/{rag_run_id}/claims")
async def get_rag_claims(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    claims = _svc(request).get_claims(rag_run_id)
    return {"claims": claims, "count": len(claims)}


@rag_router.get("/api/v1/rag/runs/{rag_run_id}/citations")
async def get_rag_citations(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    cits = _svc(request).get_citations(rag_run_id)
    return {"citations": cits, "count": len(cits)}


@rag_router.get("/api/v1/rag/runs/{rag_run_id}/validation")
async def get_rag_validation(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    val = _svc(request).get_validation(rag_run_id)
    if val is None:
        raise HTTPException(status_code=404, detail="Validation result not found.")
    return val


@rag_router.post("/api/v1/rag/runs/{rag_run_id}/external-transfer/approve")
async def approve_external_transfer(
    request: Request,
    rag_run_id: str,
    body: ApproveExternalTransferBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).approve_external_transfer(
            rag_run_id,
            expected_evidence_digest=body.expected_evidence_digest,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RagPolicyError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@rag_router.post("/api/v1/rag/runs/{rag_run_id}/external-transfer/reject")
async def reject_external_transfer(
    request: Request,
    rag_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).reject_external_transfer(rag_run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@rag_router.post("/api/v1/rag/runs/{rag_run_id}/export-evidence")
async def export_rag_evidence(
    request: Request,
    rag_run_id: str,
    body: ExportEvidenceBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    try:
        return _svc(request).export_evidence(rag_run_id, export_format=body.export_format)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
