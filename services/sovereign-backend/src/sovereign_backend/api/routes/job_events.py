"""
Job SSE endpoint and cancel endpoint — Step 23.
GET  /api/v1/jobs/events          — authenticated SSE stream
POST /api/v1/jobs/{job_id}/cancel — authenticated cancellation
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.codes import ERR_NOT_FOUND
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.events.sse import sse_event_generator
from sovereign_backend.jobs.errors import (
    ERR_JOB_NOT_FOUND, ERR_SERVICE_SHUTTING_DOWN, ERR_CANCELLATION_INVALID_STATE,
    get_job_safe_message,
)

job_events_router = APIRouter()


@job_events_router.get("/api/v1/jobs/events")
async def stream_job_events(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    """
    Authenticated SSE stream for job events.
    Token via Authorization header — never in URL or query string.
    No CORS. No renderer access. Electron main only.
    """
    broker = request.app.state.event_broker
    if broker is None:
        raise HTTPException(status_code=503, detail="Event broker unavailable")

    # Parse Last-Event-ID from headers
    raw_last_id = request.headers.get("Last-Event-ID")
    last_event_id: int | None = None
    if raw_last_id is not None:
        try:
            last_event_id = int(raw_last_id)
            if last_event_id < 0:
                last_event_id = None
        except ValueError:
            last_event_id = None

    # Parse client session ID from custom header
    client_session_id = request.headers.get("X-Backend-Session-Id")

    generator = sse_event_generator(
        broker=broker,
        last_event_id=last_event_id,
        client_session_id=client_session_id,
    )

    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
        },
    )


@job_events_router.post("/api/v1/jobs/{job_id}/cancel")
async def cancel_job(
    job_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Cancel a queued or running job."""
    import uuid as _uuid

    req_id = getattr(getattr(request, "state", None), "request_id", None)

    # Validate UUID
    try:
        _uuid.UUID(job_id)
    except ValueError:
        env = make_error_envelope(code=ERR_JOB_NOT_FOUND, message=get_job_safe_message(ERR_JOB_NOT_FOUND), request_id=req_id)
        raise HTTPException(status_code=404, detail=env.model_dump())

    mgr = request.app.state.job_manager
    if mgr is None or mgr._shutting_down:
        env = make_error_envelope(code=ERR_SERVICE_SHUTTING_DOWN, message=get_job_safe_message(ERR_SERVICE_SHUTTING_DOWN), request_id=req_id)
        raise HTTPException(status_code=503, detail=env.model_dump())

    try:
        snapshot = mgr.cancel_job(job_id)
        return snapshot
    except ValueError as exc:
        code = str(exc)
        if code == ERR_JOB_NOT_FOUND:
            env = make_error_envelope(code=code, message=get_job_safe_message(code), request_id=req_id)
            raise HTTPException(status_code=404, detail=env.model_dump())
        env = make_error_envelope(code=code, message=get_job_safe_message(code), request_id=req_id)
        raise HTTPException(status_code=409, detail=env.model_dump())
