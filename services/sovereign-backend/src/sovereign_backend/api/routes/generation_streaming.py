"""
Streaming generation & cancellation API endpoints — Step 36.
All endpoints require Bearer authentication in header only.
Never exposes model paths, PIDs, raw stderr, or token IDs.
"""
from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.generation_streaming.coordinator import StreamingGenerationCoordinator
from sovereign_backend.generation_streaming.models import GenerationSnapshot
from sovereign_backend.generation_streaming.sse import generation_sse_generator
from sovereign_backend.sessions.models import SessionGenerateRequest

__all__ = ["generation_streaming_router"]
generation_streaming_router = APIRouter()


def _get_coordinator(request: Request) -> StreamingGenerationCoordinator:
    coord = getattr(request.app.state, "streaming_generation_coordinator", None)
    if coord is not None:
        return coord
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(
                "database_unavailable",
                "Database not available.",
                request_id=req_id,
            ).model_dump(),
        )
    runtime_coord = getattr(request.app.state, "runtime_coordinator", None)
    coord = StreamingGenerationCoordinator(
        db_path=db._config.db_path,
        busy_timeout_ms=db._config.busy_timeout_ms,
        runtime_coordinator=runtime_coord,
    )
    request.app.state.streaming_generation_coordinator = coord
    return coord


@generation_streaming_router.get("/api/v1/generations/events")
async def stream_generation_events(
    request: Request,
    last_event_id: Optional[str] = Header(default=None, alias="Last-Event-ID"),
    expected_backend_session_id: Optional[str] = Header(default=None, alias="X-Backend-Session-ID"),
    _auth: AuthenticatedClient = Depends(require_auth),
):
    """Authenticated private generation SSE stream (Electron-main only)."""
    coord = _get_coordinator(request)
    parsed_last_id: Optional[int] = None
    if last_event_id is not None:
        try:
            parsed_last_id = int(last_event_id)
        except ValueError:
            parsed_last_id = None

    return StreamingResponse(
        generation_sse_generator(
            coord.broker,
            last_event_id=parsed_last_id,
            expected_backend_session_id=expected_backend_session_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
            "X-Backend-Session-ID": coord.broker.backend_session_id,
        },
    )


@generation_streaming_router.get("/api/v1/generations/{generation_run_id}", response_model=GenerationSnapshot)
async def get_generation_snapshot(
    request: Request,
    generation_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSnapshot:
    snap = _get_coordinator(request).get_snapshot(generation_run_id)
    if snap is None:
        raise HTTPException(status_code=404, detail={"error": "Generation run not found"})
    return snap


@generation_streaming_router.post(
    "/api/v1/generation-sessions/{session_id}/generate-stream",
    response_model=GenerationSnapshot,
)
async def start_session_generation_stream(
    request: Request,
    session_id: str,
    body: SessionGenerateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSnapshot:
    coord = _get_coordinator(request)
    try:
        return coord.start_stream(session_id=session_id, req=body)
    except ValueError as exc:
        msg = str(exc)
        if "not found" in msg.lower():
            raise HTTPException(status_code=404, detail={"error": msg}) from exc
        if "revision conflict" in msg.lower():
            raise HTTPException(status_code=409, detail={"error": msg}) from exc
        raise HTTPException(status_code=422, detail={"error": msg}) from exc


@generation_streaming_router.post(
    "/api/v1/generations/{generation_run_id}/cancel",
    response_model=GenerationSnapshot,
)
async def cancel_generation_stream(
    request: Request,
    generation_run_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> GenerationSnapshot:
    snap = _get_coordinator(request).cancel(generation_run_id)
    if snap is None:
        raise HTTPException(status_code=404, detail={"error": "Generation run not found"})
    return snap
