"""
Authenticated API routes for Phase 9 Step 53:
Sandboxed Terminal Execution.
No raw command endpoint exists.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.terminal_tools import (
    ArgumentValidationError,
    ExecutableDiscoveryError,
    SandboxUnavailableError,
    TerminalToolsService,
)

__all__ = ["terminal_tools_router"]
terminal_tools_router = APIRouter()


class CreateCommandProposalBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_root_id: str = Field(min_length=1, max_length=120)
    command_profile_id: str = Field(min_length=1, max_length=120)
    logical_arguments: dict[str, Any] = Field(default_factory=dict)
    working_directory_relative: str = Field(default="", max_length=1024)
    sandbox_mode: Optional[str] = Field(default=None, max_length=32)


class CommandProposalDecisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> TerminalToolsService:
    svc = getattr(request.app.state, "terminal_tools_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "terminal_tools_unavailable",
                "message": "Terminal tools service is not initialized.",
            },
        )
    return svc


@terminal_tools_router.get("/api/v1/terminal/sandbox-backends")
def list_sandbox_backends(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    return {"backends": [asdict(b) for b in svc.sandbox_registry.list_backends()]}


@terminal_tools_router.post("/api/v1/terminal/sandbox-backends/probe")
def probe_sandbox_backends(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    return {"backends": [asdict(b) for b in svc.sandbox_registry.probe_and_persist()]}


@terminal_tools_router.get("/api/v1/terminal/command-profiles")
def list_command_profiles(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    return {"profiles": svc.list_command_profiles()}


@terminal_tools_router.get("/api/v1/terminal/command-profiles/{profile_id}")
def get_command_profile(
    profile_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    prof = svc.get_command_profile(profile_id)
    if prof is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "command_profile_not_found", "message": "Command profile not found."},
        )
    return {"profile": prof}


@terminal_tools_router.post("/api/v1/terminal/command-proposals")
def create_command_proposal(
    body: CreateCommandProposalBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        prop = svc.supervisor.create_proposal(
            workspace_root_id=body.workspace_root_id,
            command_profile_id=body.command_profile_id,
            logical_arguments=body.logical_arguments,
            working_directory_relative=body.working_directory_relative,
            sandbox_mode=body.sandbox_mode,
        )
        return {"proposal": asdict(prop)}
    except (ArgumentValidationError, ExecutableDiscoveryError, SandboxUnavailableError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "command_proposal_invalid", "message": str(exc)},
        ) from exc


@terminal_tools_router.get("/api/v1/terminal/command-proposals")
def list_command_proposals(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    items = svc.repo.list_proposals(workspace_root_id=workspace_root_id)
    return {"proposals": [asdict(p) for p in items]}


@terminal_tools_router.get("/api/v1/terminal/command-proposals/{proposal_id}")
def get_command_proposal(
    proposal_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    prop = svc.repo.get_proposal(proposal_id)
    if prop is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "command_proposal_not_found", "message": "Command proposal not found."},
        )
    return {"proposal": asdict(prop)}


@terminal_tools_router.post("/api/v1/terminal/command-proposals/{proposal_id}/approve")
def approve_command_proposal(
    proposal_id: str,
    body: CommandProposalDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        prop = svc.supervisor.approve_proposal(proposal_id, expected_revision=body.expected_revision)
        return {"proposal": asdict(prop)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "command_proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "command_proposal_approve_invalid", "message": str(exc)},
        ) from exc


@terminal_tools_router.post("/api/v1/terminal/command-proposals/{proposal_id}/reject")
def reject_command_proposal(
    proposal_id: str,
    body: CommandProposalDecisionBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        prop = svc.supervisor.reject_proposal(proposal_id, expected_revision=body.expected_revision)
        return {"proposal": asdict(prop)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "command_proposal_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "command_proposal_reject_invalid", "message": str(exc)},
        ) from exc


@terminal_tools_router.get("/api/v1/terminal/executions")
def list_terminal_executions(
    request: Request,
    workspace_root_id: Optional[str] = Query(default=None, max_length=120),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    items = svc.repo.list_executions(workspace_root_id=workspace_root_id)
    return {"executions": [asdict(e) for e in items]}


@terminal_tools_router.get("/api/v1/terminal/executions/{execution_id}")
def get_terminal_execution(
    execution_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    ex = svc.repo.get_execution(execution_id)
    if ex is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "terminal_execution_not_found", "message": "Terminal execution not found."},
        )
    return {"execution": asdict(ex)}


@terminal_tools_router.post("/api/v1/terminal/executions/{execution_id}/cancel")
def cancel_terminal_execution(
    execution_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        ex = svc.supervisor.cancel_execution(execution_id)
        return {"execution": asdict(ex)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "terminal_execution_not_found", "message": str(exc)},
        ) from exc


@terminal_tools_router.get("/api/v1/terminal/executions/{execution_id}/changes")
def get_terminal_execution_changes(
    execution_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    cs = svc.repo.get_change_set_by_execution(execution_id)
    if cs is None:
        return {"changes": [], "imported_proposal_id": None}
    return {
        "change_set_id": cs.change_set_id,
        "changes": json.loads(cs.changes_json),
        "imported_proposal_id": cs.imported_proposal_id,
    }


@terminal_tools_router.post("/api/v1/terminal/executions/{execution_id}/propose-import")
def propose_import_terminal_changes(
    execution_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    svc = _get_svc(request)
    try:
        proposals = svc.propose_import_changes(execution_id)
        return {"imported_proposals": proposals}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "change_set_not_found", "message": str(exc)},
        ) from exc
