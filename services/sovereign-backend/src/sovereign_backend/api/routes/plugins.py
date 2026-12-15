"""
Authenticated API routes for Step 57: Plugin Packages, Signatures, Lifecycle, and Permissions.
No direct plugin code execution endpoint exists.
"""
from __future__ import annotations

import base64

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.extensions import ExtensionsService

__all__ = ["plugins_router"]
plugins_router = APIRouter()


class PluginPackageBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package_base64: str = Field(min_length=1, max_length=150_000_000)


class PluginRevisionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)


class PluginUpdateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package_base64: str = Field(min_length=1, max_length=150_000_000)
    approve_permission_expansion: bool = False


def _get_svc(request: Request) -> ExtensionsService:
    svc = getattr(request.app.state, "extensions_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail={"error_code": "extensions_unavailable", "message": "Extensions service is not initialized."})
    return svc


def _decode_pkg(b64: str) -> bytes:
    try:
        return base64.b64decode(b64, validate=True)
    except Exception as exc:
        raise HTTPException(status_code=400, detail={"error_code": "invalid_package_encoding", "message": "Invalid base64 package."}) from exc


@plugins_router.get("/api/v1/plugins")
async def list_plugins(
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"plugins": _get_svc(request).repo.list_plugins()}


@plugins_router.post("/api/v1/plugins/inspect")
async def inspect_plugin(
    body: PluginPackageBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    raw = _decode_pkg(body.package_base64)
    try:
        return svc.inspect_plugin_package(raw)
    except (PermissionError, ValueError) as exc:
        raise HTTPException(status_code=400, detail={"error_code": "plugin_inspection_failed", "message": str(exc)})


@plugins_router.post("/api/v1/plugins/install")
async def install_plugin(
    body: PluginPackageBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    raw = _decode_pkg(body.package_base64)
    try:
        return {"plugin": svc.install_plugin_package(raw)}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "plugin_quarantined", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "plugin_invalid", "message": str(exc)})


@plugins_router.get("/api/v1/plugins/{plugin_id}")
async def get_plugin(
    plugin_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    pkg = _get_svc(request).repo.get_plugin(plugin_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": "Plugin not found."})
    return {"plugin": pkg}


@plugins_router.get("/api/v1/plugins/{plugin_id}/versions")
async def list_plugin_versions(
    plugin_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"versions": _get_svc(request).repo.list_plugin_versions(plugin_id)}


@plugins_router.post("/api/v1/plugins/{plugin_id}/enable")
async def enable_plugin(
    plugin_id: str,
    body: PluginRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"plugin": _get_svc(request).enable_plugin(plugin_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": str(exc)})
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "plugin_enable_denied", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "plugin_conflict", "message": str(exc)})


@plugins_router.post("/api/v1/plugins/{plugin_id}/disable")
async def disable_plugin(
    plugin_id: str,
    body: PluginRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"plugin": _get_svc(request).disable_plugin(plugin_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "plugin_conflict", "message": str(exc)})


@plugins_router.post("/api/v1/plugins/{plugin_id}/revoke")
async def revoke_plugin(
    plugin_id: str,
    body: PluginRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"plugin": _get_svc(request).revoke_plugin(plugin_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "plugin_conflict", "message": str(exc)})


@plugins_router.post("/api/v1/plugins/{plugin_id}/update")
async def update_plugin(
    plugin_id: str,
    body: PluginUpdateBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    raw = _decode_pkg(body.package_base64)
    try:
        return {
            "plugin": _get_svc(request).update_plugin(
                plugin_id,
                package_bytes=raw,
                approve_permission_expansion=body.approve_permission_expansion,
            )
        }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": str(exc)})
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail={"error_code": "plugin_update_denied", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "plugin_update_invalid", "message": str(exc)})


@plugins_router.post("/api/v1/plugins/{plugin_id}/uninstall")
async def uninstall_plugin(
    plugin_id: str,
    body: PluginRevisionBody,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        return {"plugin": _get_svc(request).uninstall_plugin(plugin_id, expected_revision=body.expected_revision)}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"error_code": "plugin_not_found", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=409, detail={"error_code": "plugin_conflict", "message": str(exc)})


@plugins_router.get("/api/v1/plugins/{plugin_id}/permissions")
async def get_plugin_permissions(
    plugin_id: str,
    request: Request,
    _client: AuthenticatedClient = Depends(require_auth),
) -> dict:
    return {"permissions": _get_svc(request).repo.list_permissions("plugin", plugin_id)}
