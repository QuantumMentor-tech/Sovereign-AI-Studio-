"""
Authenticated API routes for Phase 9 Step 55: Browser Tools.
Public HTTPS/approved-HTTP URL inspection, bounded session management, and cancellation.
No generic proxy endpoint is exposed.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.browser_tools import BrowserSessionService

__all__ = ["browser_tools_router"]
browser_tools_router = APIRouter()


class InspectUrlBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(min_length=1, max_length=4096)
    allow_http: bool = False


class CreateBrowserSessionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: str = Field(default="static-fetch", min_length=1, max_length=40)
    authorization_grant_id: str = Field(min_length=1, max_length=120)
    trace_id: Optional[str] = Field(default=None, max_length=120)
    execution_run_id: Optional[str] = Field(default=None, max_length=120)
    max_pages: int = Field(default=20, ge=1, le=20)
    max_origins: int = Field(default=10, ge=1, le=20)


def _get_svc(request: Request) -> BrowserSessionService:
    svc = getattr(request.app.state, "browser_session_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "browser_tools_unavailable",
                "message": "Browser session service is not initialized.",
            },
        )
    return svc


@browser_tools_router.post("/api/v1/browser/inspect-url")
async def inspect_url(
    body: InspectUrlBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    res = svc.inspect_url(body.url, allow_http=body.allow_http)
    return res.to_sanitized_dict()


@browser_tools_router.post("/api/v1/browser/sessions")
async def create_browser_session(
    body: CreateBrowserSessionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        sess = svc.create_session(
            mode=body.mode,
            authorization_grant_id=body.authorization_grant_id,
            trace_id=body.trace_id,
            execution_run_id=body.execution_run_id,
            max_pages=body.max_pages,
            max_origins=body.max_origins,
        )
        return {"session": sess.to_sanitized_dict()}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "browser_auth_required", "message": str(exc)})
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail={"error_code": "browser_session_invalid", "message": str(exc)})


@browser_tools_router.get("/api/v1/browser/sessions")
async def list_browser_sessions(
    request: Request,
    state: Optional[str] = Query(default=None, max_length=40),
    limit: int = Query(default=50, ge=1, le=200),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    sessions = svc.repo.list_sessions(state=state, limit=limit)
    return {"sessions": [s.to_sanitized_dict() for s in sessions]}


@browser_tools_router.get("/api/v1/browser/sessions/{session_id}")
async def get_browser_session(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    sess = svc.repo.get_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail={"error_code": "session_not_found", "message": "Session not found."})
    return {"session": sess.to_sanitized_dict()}


@browser_tools_router.post("/api/v1/browser/sessions/{session_id}/cancel")
async def cancel_browser_session(
    session_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        sess = svc.cancel_session(session_id)
        return {"session": sess.to_sanitized_dict()}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "session_not_found", "message": str(exc)})
