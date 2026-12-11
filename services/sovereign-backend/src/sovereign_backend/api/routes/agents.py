"""
Authenticated API routes for Phase 8 Step 46: Agent Registry & Assignments.
Declarative registry only — no execute endpoint exists.
"""
from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.agents.models import AssignmentType
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth

__all__ = ["agents_router"]
agents_router = APIRouter()


class EnableAgentBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirm_high_risk: bool = False


class AssignSkillBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    assignment_type: AssignmentType = "optional"


def _get_service(request: Request) -> AgentRegistryService:
    svc = getattr(request.app.state, "agent_registry_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Agent registry service unavailable.")
    return svc


@agents_router.get("/api/v1/agents")
def list_agents(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"items": [asdict(a) for a in svc.agents.list_agents()]}


@agents_router.get("/api/v1/agents/{agent_id}")
def get_agent(
    agent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    agent = svc.agents.get_agent(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found.")
    return {"agent": asdict(agent)}


@agents_router.get("/api/v1/agents/{agent_id}/versions")
def list_agent_versions(
    agent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    if svc.agents.get_agent(agent_id) is None:
        raise HTTPException(status_code=404, detail="Agent not found.")
    return {"items": [asdict(v) for v in svc.agents.list_versions(agent_id)]}


@agents_router.get("/api/v1/agents/{agent_id}/compatibility")
def get_agent_compatibility(
    agent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        comp = svc.get_agent_compatibility(agent_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"compatibility": asdict(comp)}


@agents_router.post("/api/v1/agents/{agent_id}/enable")
def enable_agent(
    agent_id: str,
    body: EnableAgentBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        agent = svc.enable_agent(agent_id, confirm_high_risk=body.confirm_high_risk)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"agent": asdict(agent)}


@agents_router.post("/api/v1/agents/{agent_id}/disable")
def disable_agent(
    agent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        agent = svc.disable_agent(agent_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"agent": asdict(agent)}


@agents_router.get("/api/v1/agents/{agent_id}/skills")
def list_agent_skills(
    agent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        items = svc.list_agent_skills(agent_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"items": [asdict(i) for i in items]}


@agents_router.post("/api/v1/agents/{agent_id}/skills/{skill_id}/assign")
def assign_skill(
    agent_id: str,
    skill_id: str,
    body: AssignSkillBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        assignment = svc.assign_skill(
            agent_id=agent_id,
            skill_id=skill_id,
            assignment_type=body.assignment_type,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"assignment": asdict(assignment)}


@agents_router.post("/api/v1/agents/{agent_id}/skills/{skill_id}/unassign")
def unassign_skill(
    agent_id: str,
    skill_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        removed = svc.unassign_skill(agent_id=agent_id, skill_id=skill_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"removed": removed, "agent_id": agent_id, "skill_id": skill_id}
