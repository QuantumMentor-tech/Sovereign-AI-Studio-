"""
FastAPI routes for Step 64: Sovereign General Assistant.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.api.dependencies import require_auth

from sovereign_backend.agents.general_assistant.capabilities import list_capabilities
from sovereign_backend.agents.general_assistant.models import (
    GeneralAssistantRespondRequest,
    GeneralAssistantSettingsUpdate,
    ToolProposalDecisionRequest,
)
from sovereign_backend.agents.general_assistant.policy import (
    POLICY_PRECEDENCE_ORDER,
    POLICY_VERSION_TAG,
    load_general_assistant_manifest,
)
from sovereign_backend.agents.general_assistant.service import GeneralAssistantService
from sovereign_backend.agents.general_assistant.skills import list_skills

general_assistant_router = APIRouter(
    prefix="/api/v1/agents/general-assistant",
    tags=["general-assistant"],
    dependencies=[Depends(require_auth)],
)


def _get_service(request: Request) -> GeneralAssistantService:
    svc = getattr(request.app.state, "general_assistant_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail="General Assistant service is not available",
        )
    return svc


@general_assistant_router.get("/status")
def get_general_assistant_status(request: Request) -> dict[str, object]:
    svc = _get_service(request)
    return svc.get_status()


@general_assistant_router.get("/manifest")
def get_general_assistant_manifest() -> dict[str, object]:
    return load_general_assistant_manifest()


@general_assistant_router.get("/settings")
def get_general_assistant_settings(request: Request) -> dict[str, object]:
    svc = _get_service(request)
    return svc.get_settings().model_dump()


@general_assistant_router.patch("/settings")
def update_general_assistant_settings(
    request: Request,
    payload: GeneralAssistantSettingsUpdate,
) -> dict[str, object]:
    svc = _get_service(request)
    return svc.update_settings(payload).model_dump()


@general_assistant_router.get("/capabilities")
def get_general_assistant_capabilities() -> dict[str, object]:
    return {"capabilities": list_capabilities()}


@general_assistant_router.get("/skills")
def get_general_assistant_skills() -> dict[str, object]:
    return {"skills": list_skills()}


@general_assistant_router.get("/policy")
def get_general_assistant_policy() -> dict[str, object]:
    manifest = load_general_assistant_manifest()
    return {
        "policy_version": POLICY_VERSION_TAG,
        "precedence_order": POLICY_PRECEDENCE_ORDER,
        "high_risk_domains": manifest.get("high_risk_domains", []),
        "forbidden_actions": manifest.get("forbidden_actions", []),
    }


@general_assistant_router.post("/respond")
def respond_general_assistant(
    request: Request,
    payload: GeneralAssistantRespondRequest,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.respond(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@general_assistant_router.get("/sessions")
def list_general_assistant_sessions(
    request: Request,
    limit: int = 50,
) -> dict[str, object]:
    svc = _get_service(request)
    return {"sessions": [s.model_dump() for s in svc.repo.list_sessions(limit=limit)]}


@general_assistant_router.get("/sessions/{session_id}")
def get_general_assistant_session(
    request: Request,
    session_id: str,
) -> dict[str, object]:
    svc = _get_service(request)
    sess = svc.repo.get_session_by_session_id(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="General Assistant session not found")
    return sess.model_dump()


@general_assistant_router.get("/responses")
def list_general_assistant_responses(
    request: Request,
    session_id: str | None = None,
    limit: int = 50,
) -> dict[str, object]:
    svc = _get_service(request)
    return {"responses": svc.repo.list_responses(session_id=session_id, limit=limit)}


@general_assistant_router.get("/responses/{response_id}")
def get_general_assistant_response(
    request: Request,
    response_id: str,
) -> dict[str, object]:
    svc = _get_service(request)
    row = svc.repo.get_response(response_id)
    if row is None:
        raise HTTPException(status_code=404, detail="General Assistant response not found")
    return row


@general_assistant_router.get("/tool-proposals")
def list_general_assistant_tool_proposals(
    request: Request,
    session_id: str | None = None,
    status: str | None = None,
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "proposals": [
            p.model_dump()
            for p in svc.repo.list_tool_proposals(session_id=session_id, status=status)
        ]
    }


@general_assistant_router.post("/tool-proposals/{proposal_id}/approve")
def approve_general_assistant_tool_proposal(
    request: Request,
    proposal_id: str,
    payload: ToolProposalDecisionRequest | None = None,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.approve_tool_proposal(
            proposal_id,
            reason=payload.reason if payload else None,
        ).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@general_assistant_router.post("/tool-proposals/{proposal_id}/reject")
def reject_general_assistant_tool_proposal(
    request: Request,
    proposal_id: str,
    payload: ToolProposalDecisionRequest | None = None,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.reject_tool_proposal(
            proposal_id,
            reason=payload.reason if payload else None,
        ).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@general_assistant_router.post("/tool-proposals/{proposal_id}/execute")
def execute_general_assistant_tool_proposal(
    request: Request,
    proposal_id: str,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.execute_tool_proposal(proposal_id).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@general_assistant_router.post("/evaluations/run")
def run_general_assistant_evaluation(request: Request) -> dict[str, object]:
    svc = _get_service(request)
    return svc.run_evaluation_suite().model_dump()
