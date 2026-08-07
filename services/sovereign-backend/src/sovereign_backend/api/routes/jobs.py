"""
Job endpoints — all authenticated.
POST /api/v1/jobs         — submit job
GET  /api/v1/jobs/{job_id} — get job
GET  /api/v1/jobs          — list jobs
"""
from __future__ import annotations
import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.codes import ERR_NOT_FOUND
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.jobs.errors import (
    ERR_JOB_NOT_FOUND, ERR_JOB_QUEUE_FULL, ERR_IDEMPOTENCY_CONFLICT,
    ERR_TASK_NOT_FOUND, ERR_TASK_DISABLED, ERR_JOB_PARAMETERS_TOO_LARGE,
    ERR_SERVICE_SHUTTING_DOWN, get_job_safe_message,
)

jobs_router = APIRouter()

# HTTP 422 codes that map to 400/409/429/503
_STATUS_MAP: dict[str, int] = {
    ERR_JOB_QUEUE_FULL:           429,
    ERR_IDEMPOTENCY_CONFLICT:     409,
    ERR_TASK_NOT_FOUND:           422,
    ERR_TASK_DISABLED:            422,
    ERR_JOB_PARAMETERS_TOO_LARGE: 400,
    ERR_SERVICE_SHUTTING_DOWN:    503,
}


class JobSubmitRequest(BaseModel):
    model_config = {"extra": "forbid"}
    client_request_id: str = Field(..., min_length=36, max_length=36)
    task_type: str = Field(..., min_length=1, max_length=128)
    task_version: str = Field(..., min_length=1, max_length=32)
    parameters: dict[str, Any] = Field(default_factory=dict)

    @field_validator("client_request_id")
    @classmethod
    def must_be_uuid(cls, v: str) -> str:
        try:
            uuid.UUID(v, version=4)
        except ValueError:
            raise ValueError("client_request_id must be a valid UUID v4")
        return v


@jobs_router.post("/api/v1/jobs", status_code=202)
async def submit_job(
    request: Request,
    body: JobSubmitRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Submit a new job or return existing idempotent job."""
    req_id = getattr(getattr(request, "state", None), "request_id", None)
    mgr = request.app.state.job_manager
    try:
        snapshot = mgr.submit(
            client_request_id=body.client_request_id,
            task_type=body.task_type,
            task_version=body.task_version,
            parameters=body.parameters,
        )
        return snapshot
    except ValueError as exc:
        code = str(exc)
        status = _STATUS_MAP.get(code, 422)
        env = make_error_envelope(code=code, message=get_job_safe_message(code), request_id=req_id)
        raise HTTPException(status_code=status, detail=env.model_dump())


@jobs_router.get("/api/v1/jobs/{job_id}")
async def get_job(
    job_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Get a single job by ID."""
    # Validate UUID format
    try:
        uuid.UUID(job_id)
    except ValueError:
        req_id = getattr(getattr(request, "state", None), "request_id", None)
        env = make_error_envelope(code=ERR_JOB_NOT_FOUND, message=get_job_safe_message(ERR_JOB_NOT_FOUND), request_id=req_id)
        raise HTTPException(status_code=404, detail=env.model_dump())

    mgr = request.app.state.job_manager
    snapshot = mgr.get_job(job_id)
    if snapshot is None:
        req_id = getattr(getattr(request, "state", None), "request_id", None)
        env = make_error_envelope(code=ERR_JOB_NOT_FOUND, message=get_job_safe_message(ERR_JOB_NOT_FOUND), request_id=req_id)
        raise HTTPException(status_code=404, detail=env.model_dump())
    return snapshot


@jobs_router.get("/api/v1/jobs")
async def list_jobs(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    state: Annotated[str | None, Query()] = None,
) -> dict:
    """List recent jobs, newest first."""
    # Validate state filter
    valid_states = {"queued", "running", "cancelling", "cancelled", "succeeded", "failed", "timed-out"}
    if state is not None and state not in valid_states:
        req_id = getattr(getattr(request, "state", None), "request_id", None)
        from sovereign_backend.errors.codes import ERR_INVALID_REQUEST
        env = make_error_envelope(code=ERR_INVALID_REQUEST, message="Invalid state filter.", request_id=req_id)
        raise HTTPException(status_code=400, detail=env.model_dump())

    mgr = request.app.state.job_manager
    return mgr.list_jobs(limit=limit, state=state)
