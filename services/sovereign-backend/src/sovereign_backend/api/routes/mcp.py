"""
Authenticated API routes for Step 57: MCP Server Registry, Lifecycle, and Normalized Capabilities.
No generic raw MCP request endpoint is exposed.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.extensions import ExtensionsService

__all__ = ["mcp_router"]
mcp_router = APIRouter()


class RegisterMcpServerBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    protocol_version: str = Field(min_length=1, max_length=32)
    transport_type: str = Field(min_length=1, max_length=40)
    remote_origin: Optional[str] = Field(default=None, max_length=2048)
    permissions: list[str] = Field(default_factory=list, max_length=20)


class McpRevisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


def _get_svc(request: Request) -> ExtensionsService:
    svc = getattr(request.app.state, "extensions_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail={"error_code": "extensions_unavailable", "message": "Extensions service is not initialized."})
    return svc


@mcp_router.get("/api/v1/mcp/servers")
async def list_mcp_servers(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"servers": _get_svc(request).repo.list_mcp_servers()}


@mcp_router.post("/api/v1/mcp/servers/register")
async def register_mcp_server(
    body: RegisterMcpServerBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    try:
        srv = svc.register_mcp_server(
            display_name=body.display_name,
            description=body.description,
            protocol_version=body.protocol_version,
            transport_type=body.transport_type,
            remote_origin=body.remote_origin,
            permissions=body.permissions or None,
        )
        return {"server": srv}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "mcp_policy_denied", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "mcp_invalid_registration", "message": str(exc)})


@mcp_router.get("/api/v1/mcp/servers/{server_id}")
async def get_mcp_server(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    srv = _get_svc(request).repo.get_mcp_server(server_id)
    if srv is None:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": "MCP server not found."})
    return {"server": srv}


@mcp_router.post("/api/v1/mcp/servers/{server_id}/validate")
async def validate_mcp_server(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"server": _get_svc(request).validate_mcp_server(server_id)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": str(exc)})
    except (ValueError, PermissionError) as exc:
        raise HTTPException(status_code=400, detail={"error_code": "mcp_validation_failed", "message": str(exc)})


@mcp_router.post("/api/v1/mcp/servers/{server_id}/connect")
async def connect_mcp_server(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"server": _get_svc(request).connect_mcp_server(server_id)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": str(exc)})
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "mcp_connect_denied", "message": str(exc)})


@mcp_router.post("/api/v1/mcp/servers/{server_id}/disconnect")
async def disconnect_mcp_server(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"server": _get_svc(request).disconnect_mcp_server(server_id)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": str(exc)})


@mcp_router.post("/api/v1/mcp/servers/{server_id}/enable")
async def enable_mcp_server(
    server_id: str,
    body: McpRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"server": _get_svc(request).enable_mcp_server(server_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": str(exc)})
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "mcp_enable_denied", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "mcp_conflict", "message": str(exc)})


@mcp_router.post("/api/v1/mcp/servers/{server_id}/disable")
async def disable_mcp_server(
    server_id: str,
    body: McpRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"server": _get_svc(request).disable_mcp_server(server_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "mcp_server_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "mcp_conflict", "message": str(exc)})


@mcp_router.get("/api/v1/mcp/servers/{server_id}/tools")
async def list_mcp_tools(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"tools": _get_svc(request).repo.list_mcp_tools(server_id)}


@mcp_router.get("/api/v1/mcp/servers/{server_id}/resources")
async def list_mcp_resources(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"resources": _get_svc(request).repo.list_mcp_resources(server_id)}


@mcp_router.get("/api/v1/mcp/servers/{server_id}/prompts")
async def list_mcp_prompts(
    server_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"prompts": _get_svc(request).repo.list_mcp_prompts(server_id)}
