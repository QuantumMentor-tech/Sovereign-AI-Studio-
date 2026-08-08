"""
Preferences endpoints — Step 26.
GET   /api/v1/preferences — get preferences
PATCH /api/v1/preferences — partial update (optimistic concurrency)
Authentication required.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.preferences.models import PreferencesPatchRequest, PreferencesResponse

__all__ = ["preferences_router"]

preferences_router = APIRouter()

_ERR_CONFLICT = "preferences_revision_conflict"
_ERR_DB = "database_unavailable"


def _get_prefs_service(request: Request):
    svc = getattr(request.app.state, "preferences_service", None)
    if svc is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Preferences service is not available.", request_id=req_id).model_dump(),
        )
    return svc


@preferences_router.get("/api/v1/preferences", response_model=PreferencesResponse)
async def get_preferences(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PreferencesResponse:
    svc = _get_prefs_service(request)
    return await svc.get_preferences()


@preferences_router.patch("/api/v1/preferences", response_model=PreferencesResponse)
async def patch_preferences(
    body: PreferencesPatchRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> PreferencesResponse:
    svc = _get_prefs_service(request)
    req_id = getattr(request.state, "request_id", None)
    corr_id = getattr(request.state, "correlation_id", None)

    response, conflict = await svc.patch_preferences(body)
    if conflict:
        env = make_error_envelope(
            _ERR_CONFLICT,
            "Preferences revision conflict. Reload preferences and retry.",
            request_id=req_id, correlation_id=corr_id,
        )
        raise HTTPException(status_code=409, detail=env.model_dump())
    return response
