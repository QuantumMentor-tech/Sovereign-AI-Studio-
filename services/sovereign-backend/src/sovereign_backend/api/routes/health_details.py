"""
Deep health endpoint — Step 24.
GET /api/v1/health/details — authenticated, lightweight, no external I/O.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.health.service import build_deep_health_response
from sovereign_backend.health.models import DeepHealthResponse

__all__ = ["health_details_router"]

health_details_router = APIRouter()

DEEP_HEALTH_PATH = "/api/v1/health/details"


@health_details_router.get(DEEP_HEALTH_PATH, response_model=DeepHealthResponse)
async def get_deep_health(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> DeepHealthResponse:
    """
    Authenticated deep health check.
    Returns component-level health and safe metrics.
    No paths, no PID, no token, no port, no host.
    """
    return build_deep_health_response(request.app)
