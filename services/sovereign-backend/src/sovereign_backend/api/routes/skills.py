"""
Authenticated API routes for Phase 8 Step 46: Skill Manifest Registry.
Declarative registry only — no execute endpoint exists.
"""
from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth

__all__ = ["skills_router"]
skills_router = APIRouter()


def _get_service(request: Request) -> AgentRegistryService:
    svc = getattr(request.app.state, "agent_registry_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Skill registry service unavailable.")
    return svc


@skills_router.get("/api/v1/skills")
def list_skills(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"items": [asdict(s) for s in svc.skills.list_skills()]}


@skills_router.get("/api/v1/skills/{skill_id}")
def get_skill(
    skill_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    skill = svc.skills.get_skill(skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found.")
    return {"skill": asdict(skill)}


@skills_router.get("/api/v1/skills/{skill_id}/versions")
def list_skill_versions(
    skill_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    if svc.skills.get_skill(skill_id) is None:
        raise HTTPException(status_code=404, detail="Skill not found.")
    return {"items": [asdict(v) for v in svc.skills.list_versions(skill_id)]}


@skills_router.get("/api/v1/skills/{skill_id}/compatibility")
def get_skill_compatibility(
    skill_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        comp = svc.get_skill_compatibility(skill_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"compatibility": asdict(comp)}
