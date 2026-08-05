"""
Task catalog endpoint — authenticated.
GET /api/v1/tasks/catalog
Returns safe catalog entries — no handler names, no import paths.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth

tasks_router = APIRouter()


@tasks_router.get("/api/v1/tasks/catalog")
async def get_task_catalog(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Return safe task catalog entries."""
    mgr = request.app.state.job_manager
    return {"tasks": mgr._registry.get_catalog()}
