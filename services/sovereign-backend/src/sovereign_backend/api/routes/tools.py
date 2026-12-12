"""
Authenticated API routes for Phase 9 Step 51:
Unified Tool Protocol and Tool Registry.
No generic renderer invoke endpoint exists.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.tools import TOOL_PROTOCOL_VERSION, ToolRegistry

__all__ = ["tools_router"]
tools_router = APIRouter()


class ToolToggleBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_registry(request: Request) -> ToolRegistry:
    reg = getattr(request.app.state, "tool_registry", None)
    if reg is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "tool_registry_unavailable",
                "message": "Tool registry is not initialized.",
            },
        )
    return reg


@tools_router.get("/api/v1/tools")
def list_tools(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    return {"tools": reg.list_tools()}


@tools_router.get("/api/v1/tools/{tool_id}")
def get_tool(
    tool_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    tool = reg.get_tool(tool_id)
    if tool is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": "Tool not found."},
        )
    return {"tool": tool}


@tools_router.get("/api/v1/tools/{tool_id}/versions")
def list_tool_versions(
    tool_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    if reg.get_tool(tool_id) is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": "Tool not found."},
        )
    return {"versions": [asdict(v) for v in reg.list_versions(tool_id)]}


@tools_router.get("/api/v1/tools/{tool_id}/compatibility")
def get_tool_compatibility(
    tool_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    try:
        rec = reg.evaluate_compatibility(tool_id)
        return {"compatibility": asdict(rec)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": str(exc)},
        ) from exc


@tools_router.post("/api/v1/tools/{tool_id}/enable")
def enable_tool(
    tool_id: str,
    body: ToolToggleBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    try:
        state = reg.enable_tool(tool_id, expected_revision=body.expected_revision, updated_by="user")
        return {"enable_state": asdict(state), "tool": reg.get_tool(tool_id)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"error_code": "tool_revision_conflict", "message": str(exc)},
        ) from exc


@tools_router.post("/api/v1/tools/{tool_id}/disable")
def disable_tool(
    tool_id: str,
    body: ToolToggleBody,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    try:
        state = reg.disable_tool(tool_id, expected_revision=body.expected_revision, updated_by="user")
        return {"enable_state": asdict(state), "tool": reg.get_tool(tool_id)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": str(exc)},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={"error_code": "tool_revision_conflict", "message": str(exc)},
        ) from exc


@tools_router.post("/api/v1/tools/{tool_id}/validate")
def validate_tool(
    tool_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    try:
        rec = reg.validate_tool(tool_id)
        return {"validation": asdict(rec)}
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "tool_not_found", "message": str(exc)},
        ) from exc


@tools_router.get("/api/v1/tool-protocol")
def get_tool_protocol(
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    return {
        "tool_protocol_version": TOOL_PROTOCOL_VERSION,
        "supported_major": 1,
        "active_executor_kinds": ["built-in-python"],
        "active_permissions": ["tool.registry.read", "tool.invoke"],
    }


@tools_router.get("/api/v1/tool-registry/health")
def get_tool_registry_health(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    return {"health": reg.get_health()}


@tools_router.get("/api/v1/tool-invocations/{invocation_id}")
def get_tool_invocation(
    invocation_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, Any]:
    reg = _get_registry(request)
    inv = reg.repo.get_invocation(invocation_id)
    if inv is None:
        raise HTTPException(
            status_code=404,
            detail={"error_code": "invocation_not_found", "message": "Tool invocation not found."},
        )
    return {"invocation": asdict(inv)}
