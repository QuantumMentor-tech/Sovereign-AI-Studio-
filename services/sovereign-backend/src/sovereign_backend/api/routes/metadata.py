"""
Runtime metadata endpoint.
GET /api/v1/meta/runtime — authenticated, safe fields only.
No env vars, no token, no home dir, no hostname, no paths, no package list.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.constants import RUNTIME_METADATA_PATH
from sovereign_backend.models.metadata import CapabilityStatus, RuntimeMetadataResponse

__all__ = ["metadata_router"]

metadata_router = APIRouter()


@metadata_router.get(RUNTIME_METADATA_PATH, response_model=RuntimeMetadataResponse)
async def runtime_metadata(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> RuntimeMetadataResponse:
    """
    Authenticated safe runtime metadata.
    Capability statuses are truthful — nothing is configured yet in Step 19.
    """
    state = request.app.state.service_state
    settings = request.app.state.settings
    db_manager = getattr(request.app.state, "db_manager", None)

    from sovereign_backend.models.metadata import build_capability_status
    return RuntimeMetadataResponse(
        process_id=state.process_id,
        bound_host=state.bound_host,
        bound_port=state.bound_port,
        enable_api_docs=settings.enable_api_docs,
        service_status=state.status,
        capabilities=build_capability_status(db_manager),
    )
