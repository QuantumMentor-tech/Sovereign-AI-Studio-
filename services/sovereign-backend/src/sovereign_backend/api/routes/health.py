"""
Health endpoints.
GET /-/live   — public, minimal liveness
GET /api/v1/health/ready — authenticated readiness
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.constants import LIVENESS_PATH, READINESS_PATH
from sovereign_backend.errors.codes import ERR_SERVICE_NOT_READY
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.models.health import LivenessResponse, ReadinessResponse

__all__ = ["liveness_router", "readiness_router"]

liveness_router = APIRouter()
readiness_router = APIRouter()


@liveness_router.get(LIVENESS_PATH, response_model=LivenessResponse)
async def liveness() -> LivenessResponse:
    """
    Minimal public liveness check.
    No authentication. No versions. No port. No state.
    """
    return LivenessResponse()


@readiness_router.get(READINESS_PATH, response_model=ReadinessResponse)
async def readiness(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ReadinessResponse:
    """
    Authenticated readiness check.
    Returns 503 when the service state is not ready.
    """
    service_state = request.app.state.service_state
    if not service_state.is_ready:
        req_id = getattr(request.state, "request_id", None)
        env = make_error_envelope(
            code=ERR_SERVICE_NOT_READY,
            message="The service is not yet ready.",
            request_id=req_id,
        )
        raise HTTPException(status_code=503, detail=env.model_dump())

    return ReadinessResponse()
