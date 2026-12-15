"""
Authenticated API routes for Step 57: Extension Policies, Audit, and Quarantine.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.extensions import ExtensionsService

__all__ = ["extensions_router"]
extensions_router = APIRouter()


def _get_svc(request: Request) -> ExtensionsService:
    svc = getattr(request.app.state, "extensions_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail={"error_code": "extensions_unavailable", "message": "Extensions service is not initialized."})
    return svc


@extensions_router.get("/api/v1/extensions/policies")
async def get_extension_policies(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return _get_svc(request).get_policies()


@extensions_router.get("/api/v1/extensions/audit")
async def list_extension_audit(
    request: Request,
    limit: int = Query(default=100, ge=1, le=500),
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"events": svc.repo.list_audit_events(limit=limit)}


@extensions_router.get("/api/v1/extensions/quarantine")
async def list_extension_quarantine(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    return {"quarantine": svc.repo.list_quarantine()}
