"""
Hardware capability API endpoints — Step 31.
GET  /api/v1/hardware/capabilities — cached snapshot
POST /api/v1/hardware/refresh      — force refresh

Authentication required. No probe options accepted from renderer.
Responses contain no hostnames, serials, UUIDs, MACs, or paths.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.hardware.models import HardwareRefreshResult, HardwareSnapshot
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["hardware_router"]
hardware_router = APIRouter()

_ERR_HW = "hardware_service_unavailable"


def _get_hw_service(request: Request):
    svc = getattr(request.app.state, "hardware_service", None)
    if svc is None:
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(
                _ERR_HW, "Hardware detection service not available.",
                request_id=req_id,
            ).model_dump(),
        )
    return svc


@hardware_router.get("/api/v1/hardware/capabilities", response_model=HardwareRefreshResult)
async def get_capabilities(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> HardwareRefreshResult:
    """Return cached hardware snapshot. No path. No serial. No fingerprint."""
    svc = _get_hw_service(request)
    return await svc.get_capabilities()


@hardware_router.post("/api/v1/hardware/refresh", response_model=HardwareRefreshResult)
async def refresh_capabilities(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> HardwareRefreshResult:
    """Force hardware refresh. Accepts no probe options. No renderer input affects probes."""
    svc = _get_hw_service(request)
    svc.clear_cache()
    return await svc.refresh()
