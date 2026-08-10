"""
Model discovery API endpoints — Step 32.
All endpoints require authentication.
Private paths accepted from Electron main only.
Responses never echo private paths.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.model_discovery.models import (
    DiscoveryStartRequest, DiscoveryRunSummary, DiscoveryCandidateSummary,
    CandidateRegistrationRequest, DiscoveryMetadataResponse,
)

__all__ = ["model_discovery_router"]
model_discovery_router = APIRouter()

_ERR_DB = "database_unavailable"
_ERR_SVC = "discovery_service_unavailable"


def _require_db(request: Request):
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Database not available.",
                                       request_id=req_id).model_dump(),
        )
    return db


def _get_discovery_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.model_discovery.service import ModelDiscoveryService
    return ModelDiscoveryService(db._config.db_path, db._config.busy_timeout_ms)


def _get_repo(request: Request):
    db = _require_db(request)
    from sovereign_backend.model_discovery.repository import DiscoveryRepository
    return DiscoveryRepository(db._config.db_path, db._config.busy_timeout_ms)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ── Start discovery ───────────────────────────────────────────────────────────

class DiscoveryStartBody(BaseModel):
    """Request body for starting discovery. source_path from Electron main only."""
    project_id: str
    workspace_id: Optional[str] = None
    source_path: str          # private — from Electron main, never from renderer
    source_kind: str = "directory"


class DiscoveryStartResponse(BaseModel):
    model_config = {"frozen": True}
    discovery_run_id: str
    job_id: Optional[str] = None
    status: str = "queued"


@model_discovery_router.post("/api/v1/models/discovery/start",
                              response_model=DiscoveryStartResponse)
async def start_discovery(
    request: Request,
    body: DiscoveryStartBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> DiscoveryStartResponse:
    """Start a model discovery run. source_path from Electron main only."""
    db = _require_db(request)
    repo = _get_repo(request)

    # Create discovery run record
    run_id = repo.create_run(
        project_id=body.project_id,
        workspace_id=body.workspace_id,
        source_kind=body.source_kind,
        source_root_private=body.source_path,  # stored privately
    )

    # Submit discovery job
    job_id: Optional[str] = None
    job_manager = getattr(request.app.state, "job_manager", None)
    if job_manager is not None:
        try:
            job = job_manager.submit_job(
                task_type="models.discover-local",
                task_version="1.0",
                parameters={
                    "run_id": run_id,
                    "source_path": body.source_path,
                    "source_kind": body.source_kind,
                    "db_path": str(db._config.db_path),
                },
                client_request_id=f"discovery-{run_id[:8]}",
            )
            job_id = job.job_id
            # Update run with job ID
            repo.update_run_status(run_id, "queued", failure_code=None)
        except Exception:
            repo.update_run_status(run_id, "failed", failure_code="job_submission_failed")
            raise HTTPException(status_code=500, detail={"error": "Failed to submit discovery job"})

    return DiscoveryStartResponse(
        discovery_run_id=run_id,
        job_id=job_id,
        status="queued",
    )


# ── List runs ─────────────────────────────────────────────────────────────────

@model_discovery_router.get("/api/v1/models/discovery/runs")
async def list_runs(
    request: Request,
    project_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[dict]:
    """List discovery runs for a project. No private paths in response."""
    repo = _get_repo(request)
    return repo.list_runs(project_id)


# ── Get run ───────────────────────────────────────────────────────────────────

@model_discovery_router.get("/api/v1/models/discovery/runs/{run_id}")
async def get_run(
    request: Request,
    run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    repo = _get_repo(request)
    run = repo.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail={"error": "Discovery run not found"})
    return run


# ── List candidates ───────────────────────────────────────────────────────────

@model_discovery_router.get("/api/v1/models/discovery/runs/{run_id}/candidates")
async def list_candidates(
    request: Request,
    run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[dict]:
    """List candidates for a discovery run. No private paths in response."""
    repo = _get_repo(request)
    return repo.list_candidates(run_id)


# ── Register candidate ────────────────────────────────────────────────────────

class RegisterBody(BaseModel):
    project_id: str
    workspace_id: Optional[str] = None
    display_name: Optional[str] = None


@model_discovery_router.post("/api/v1/models/discovery/candidates/{candidate_id}/register")
async def register_candidate(
    request: Request,
    candidate_id: str,
    body: RegisterBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_discovery_svc(request)
    result = svc.register_candidate(
        candidate_id=candidate_id,
        project_id=body.project_id,
        workspace_id=body.workspace_id,
        display_name=body.display_name,
        db_write_lock=None,
    )
    if result is None:
        raise HTTPException(status_code=422, detail={"error": "Candidate not found or already registered"})
    return result


# ── Ignore candidate ──────────────────────────────────────────────────────────

@model_discovery_router.post("/api/v1/models/discovery/candidates/{candidate_id}/ignore")
async def ignore_candidate(
    request: Request,
    candidate_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    repo = _get_repo(request)
    candidate = repo.get_candidate(candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail={"error": "Candidate not found"})
    repo.update_candidate_state(candidate_id, "ignored")
    return {"candidate_id": candidate_id, "state": "ignored"}


# ── Refresh source ────────────────────────────────────────────────────────────

@model_discovery_router.post("/api/v1/models/{model_id}/source/refresh")
async def refresh_source(
    request: Request,
    model_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_discovery_svc(request)
    state = svc.refresh_source(model_id)
    if state is None:
        raise HTTPException(status_code=404, detail={"error": "Model source not found"})
    return {"model_id": model_id, "availability_state": state}


# ── Get metadata ──────────────────────────────────────────────────────────────

@model_discovery_router.get("/api/v1/models/{model_id}/discovery-metadata",
                             response_model=DiscoveryMetadataResponse)
async def get_discovery_metadata(
    request: Request,
    model_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> DiscoveryMetadataResponse:
    svc = _get_discovery_svc(request)
    meta = svc.get_metadata(model_id)
    if meta is None:
        raise HTTPException(status_code=404, detail={"error": "Model metadata not found"})
    runtime = []
    try:
        runtime = json.loads(meta.get("runtime_compatibility_json", "[]"))
    except Exception:
        pass
    return DiscoveryMetadataResponse(
        model_id=model_id,
        architecture_hint=meta.get("architecture_hint"),
        model_family_hint=meta.get("model_family_hint"),
        quantization_hint=meta.get("quantization_hint"),
        context_length=meta.get("context_length"),
        parameter_count=meta.get("parameter_count"),
        tensor_count=meta.get("tensor_count"),
        tokenizer_type=meta.get("tokenizer_type"),
        runtime_compatibility=runtime,
        metadata_confidence=meta.get("metadata_confidence", "unknown"),
    )
