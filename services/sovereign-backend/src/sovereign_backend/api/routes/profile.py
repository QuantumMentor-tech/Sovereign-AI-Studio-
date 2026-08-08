"""
Profile endpoints — Step 26.
GET  /api/v1/profile — get local profile
PUT  /api/v1/profile — update local profile (optimistic concurrency)
Authentication required.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.profile.models import ProfileUpdateRequest, ProfileResponse

__all__ = ["profile_router"]

profile_router = APIRouter()

_ERR_CONFLICT = "profile_revision_conflict"
_ERR_DB = "database_unavailable"


def _get_profile_service(request: Request):
    svc = getattr(request.app.state, "profile_service", None)
    if svc is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Profile service is not available.", request_id=req_id).model_dump(),
        )
    return svc


@profile_router.get("/api/v1/profile", response_model=ProfileResponse)
async def get_profile(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    svc = _get_profile_service(request)
    return await svc.get_profile()


@profile_router.put("/api/v1/profile", response_model=ProfileResponse)
async def update_profile(
    body: ProfileUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    svc = _get_profile_service(request)
    req_id = getattr(request.state, "request_id", None)
    corr_id = getattr(request.state, "correlation_id", None)

    response, conflict = await svc.update_profile(body)
    if conflict:
        env = make_error_envelope(
            _ERR_CONFLICT,
            "Profile revision conflict. Reload the current profile and retry.",
            request_id=req_id, correlation_id=corr_id,
        )
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response
