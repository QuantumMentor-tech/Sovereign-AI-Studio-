"""
Unified ExtensionsService facade for Step 57:
MCP server lifecycle, capability normalization, plugin package inspection,
signature verification, quarantine, permission review, crash isolation, and audit.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path
from typing import Any

from sovereign_backend.extensions.mcp import (
    BuiltInTestMcpTransport,
    NotificationRateLimiter,
    normalize_mcp_prompts,
    normalize_mcp_resources,
    normalize_mcp_tools,
    validate_mcp_protocol_version,
    validate_remote_mcp_origin,
)
from sovereign_backend.extensions.models import (
    AVAILABLE_PLUGIN_RUNTIMES,
    EXTENSION_FRAMEWORK_VERSION,
    MAX_CRASHES_BEFORE_QUARANTINE,
    MCP_TRANSPORT_TYPES,
    utc_now_iso,
)
from sovereign_backend.extensions.permissions import (
    diff_permission_expansion,
    validate_extension_permissions,
)
from sovereign_backend.extensions.plugins import (
    inspect_sovplugin_archive,
    validate_plugin_manifest,
    verify_payload_checksums,
    verify_plugin_signature,
)
from sovereign_backend.extensions.repository import ExtensionsRepository


class ExtensionsService:
    def __init__(
        self,
        db_path: str | Path,
        *,
        trusted_publisher_keys: dict[str, bytes] | None = None,
    ) -> None:
        self.repo = ExtensionsRepository(db_path)
        self.trusted_publisher_keys: dict[str, bytes] = dict(trusted_publisher_keys or {})
        self.notifications = NotificationRateLimiter()
        self._crash_counts: dict[str, int] = {}

    def recover_on_startup(self) -> int:
        return self.repo.recover_on_startup(utc_now_iso())

    def _audit(self, event_type: str, subject_kind: str, subject_id: str, metadata: dict[str, Any] | None = None) -> None:
        self.repo.add_audit_event({
            "audit_event_id": f"eaud_{uuid.uuid4().hex[:12]}",
            "event_type": event_type,
            "subject_kind": subject_kind,
            "subject_id": subject_id,
            "metadata": metadata or {},
            "created_at": utc_now_iso(),
        })

    def get_policies(self) -> dict[str, Any]:
        return {
            "framework_version": EXTENSION_FRAMEWORK_VERSION,
            "supported_mcp_versions": ["2026-07-28", "2025-11-25"],
            "available_plugin_runtimes": sorted(AVAILABLE_PLUGIN_RUNTIMES),
            "sampling_enabled": False,
            "automatic_resource_ingestion": False,
            "renderer_plugin_injection": False,
            "in_process_plugins": False,
            "plugins_enabled_by_default": False,
        }

    # ── MCP Servers ──────────────────────────────────────────────────────────

    def register_mcp_server(
        self,
        *,
        display_name: str,
        description: str = "",
        protocol_version: str,
        transport_type: str,
        remote_origin: str | None = None,
        permissions: list[str] | None = None,
        trust_state: str = "quarantined",
    ) -> dict[str, Any]:
        proto = validate_mcp_protocol_version(protocol_version)
        if transport_type not in MCP_TRANSPORT_TYPES:
            raise ValueError(f"Unsupported MCP transport '{transport_type}'.")
        clean_origin: str | None = None
        if transport_type == "https-remote":
            if not remote_origin:
                raise ValueError("remote_origin is required for https-remote transport.")
            clean_origin = validate_remote_mcp_origin(remote_origin)

        clean_perms = validate_extension_permissions(permissions or ["mcp.tools.discover"])
        now = utc_now_iso()
        srv_id = str(uuid.uuid4())
        srv = {
            "mcp_server_id": srv_id,
            "display_name": display_name.strip()[:200],
            "description": description.strip()[:5000],
            "protocol_version": proto,
            "transport_type": transport_type,
            "trust_state": trust_state,
            "lifecycle_state": "quarantined" if trust_state == "quarantined" else "registered",
            "capabilities": {},
            "tool_count": 0,
            "resource_count": 0,
            "prompt_count": 0,
            "permission_profile": clean_perms,
            "sandbox_profile": "restricted",
            "provenance": {"source": "user-registered"},
            "remote_origin": clean_origin,
            "revision": 1,
            "created_at": now,
            "updated_at": now,
            "last_connected_at": None,
        }
        self.repo.upsert_mcp_server(srv)
        self._audit("MCP server registered", "mcp", srv_id, {"transport": transport_type, "protocol": proto})
        return self.repo.get_mcp_server(srv_id) or srv

    def validate_mcp_server(self, server_id: str) -> dict[str, Any]:
        srv = self.repo.get_mcp_server(server_id)
        if srv is None:
            raise LookupError(f"MCP server '{server_id}' not found.")
        validate_mcp_protocol_version(srv["protocol_version"])
        if srv["transport_type"] == "https-remote" and srv["remote_origin"]:
            validate_remote_mcp_origin(srv["remote_origin"])
        srv["lifecycle_state"] = "disabled"
        srv["updated_at"] = utc_now_iso()
        self.repo.upsert_mcp_server(srv)
        self._audit("MCP server validated", "mcp", server_id)
        return self.repo.get_mcp_server(server_id) or srv

    def enable_mcp_server(self, server_id: str, *, expected_revision: int) -> dict[str, Any]:
        srv = self.repo.get_mcp_server(server_id)
        if srv is None:
            raise LookupError(f"MCP server '{server_id}' not found.")
        if srv["revision"] != expected_revision:
            raise ValueError("MCP server revision conflict.")
        if srv["lifecycle_state"] in {"quarantined", "revoked", "invalid"} or srv["trust_state"] in {"unsigned", "revoked", "invalid"}:
            raise PermissionError(f"MCP server '{server_id}' cannot be enabled in state '{srv['lifecycle_state']}'.")
        srv["lifecycle_state"] = "disconnected"
        srv["updated_at"] = utc_now_iso()
        self.repo.upsert_mcp_server(srv)
        self._audit("MCP server enabled", "mcp", server_id)
        return self.repo.get_mcp_server(server_id) or srv

    def disable_mcp_server(self, server_id: str, *, expected_revision: int) -> dict[str, Any]:
        srv = self.repo.get_mcp_server(server_id)
        if srv is None:
            raise LookupError(f"MCP server '{server_id}' not found.")
        if srv["revision"] != expected_revision:
            raise ValueError("MCP server revision conflict.")
        srv["lifecycle_state"] = "disabled"
        srv["updated_at"] = utc_now_iso()
        self.repo.upsert_mcp_server(srv)
        self.repo.revoke_all_permissions("mcp", server_id, utc_now_iso())
        self._audit("MCP server disabled", "mcp", server_id)
        return self.repo.get_mcp_server(server_id) or srv

    def connect_mcp_server(self, server_id: str) -> dict[str, Any]:
        srv = self.repo.get_mcp_server(server_id)
        if srv is None:
            raise LookupError(f"MCP server '{server_id}' not found.")
        if srv["lifecycle_state"] in {"disabled", "quarantined", "revoked", "invalid"}:
            raise PermissionError(f"Cannot connect MCP server in state '{srv['lifecycle_state']}'.")

        if srv["transport_type"] == "test-in-memory":
            discovery = BuiltInTestMcpTransport().discover()
        else:
            discovery = {"capabilities": {}, "tools": [], "resources": [], "prompts": []}

        tools = normalize_mcp_tools(server_id=server_id, raw_tools=discovery.get("tools", []))
        resources = normalize_mcp_resources(server_id=server_id, raw_resources=discovery.get("resources", []))
        prompts = normalize_mcp_prompts(server_id=server_id, raw_prompts=discovery.get("prompts", []))

        self.repo.replace_mcp_tools(server_id, tools)
        self.repo.replace_mcp_resources(server_id, resources)
        self.repo.replace_mcp_prompts(server_id, prompts)

        now = utc_now_iso()
        srv["capabilities"] = discovery.get("capabilities", {})
        srv["tool_count"] = len(tools)
        srv["resource_count"] = len(resources)
        srv["prompt_count"] = len(prompts)
        srv["lifecycle_state"] = "connected"
        srv["last_connected_at"] = now
        srv["updated_at"] = now
        self.repo.upsert_mcp_server(srv)
        self._audit("MCP server connected", "mcp", server_id, {"tools": len(tools), "resources": len(resources), "prompts": len(prompts)})
        return self.repo.get_mcp_server(server_id) or srv

    def disconnect_mcp_server(self, server_id: str) -> dict[str, Any]:
        srv = self.repo.get_mcp_server(server_id)
        if srv is None:
            raise LookupError(f"MCP server '{server_id}' not found.")
        srv["lifecycle_state"] = "disconnected"
        srv["updated_at"] = utc_now_iso()
        self.repo.upsert_mcp_server(srv)
        self._audit("MCP server disconnected", "mcp", server_id)
        return self.repo.get_mcp_server(server_id) or srv

    # ── Plugins ──────────────────────────────────────────────────────────────

    def inspect_plugin_package(self, package_bytes: bytes) -> dict[str, Any]:
        pkg_checksum = hashlib.sha256(package_bytes).hexdigest()
        entries = inspect_sovplugin_archive(package_bytes)
        verify_payload_checksums(entries)
        raw_manifest = json.loads(entries["manifest.json"].decode("utf-8"))
        manifest, manifest_checksum = validate_plugin_manifest(raw_manifest)
        sig_state, key_fp = verify_plugin_signature(
            entries=entries,
            manifest=manifest,
            manifest_checksum=manifest_checksum,
            trusted_publisher_keys=self.trusted_publisher_keys,
        )
        return {
            "manifest": manifest,
            "package_checksum": pkg_checksum,
            "manifest_checksum": manifest_checksum,
            "signature_state": sig_state,
            "key_fingerprint": key_fp,
            "file_count": len(entries),
        }

    def install_plugin_package(self, package_bytes: bytes) -> dict[str, Any]:
        pkg_checksum = hashlib.sha256(package_bytes).hexdigest()
        inspected = self.inspect_plugin_package(package_bytes)
        manifest = inspected["manifest"]
        sig_state = inspected["signature_state"]
        plugin_id = manifest["plugin_id"]
        now = utc_now_iso()

        if sig_state in {"invalid-signature", "revoked-signature"}:
            self.repo.add_quarantine({
                "quarantine_id": f"equar_{uuid.uuid4().hex[:12]}",
                "subject_kind": "plugin",
                "subject_id": plugin_id,
                "display_name": manifest["display_name"],
                "reason": f"Rejected due to {sig_state}.",
                "signature_state": sig_state,
                "validation_failures": [sig_state],
                "requested_permissions": manifest["permissions"],
                "package_checksum": pkg_checksum,
                "status": "quarantined",
                "created_at": now,
            })
            self._audit("plugin quarantined", "plugin", plugin_id, {"signature_state": sig_state})
            raise PermissionError(f"Plugin '{plugin_id}' quarantined due to {sig_state}.")

        initial_state = "quarantined" if sig_state == "missing-signature" else "disabled"
        pkg = {
            "plugin_id": plugin_id,
            "display_name": str(manifest["display_name"])[:200],
            "description": str(manifest.get("description", ""))[:5000],
            "publisher": str(manifest["publisher"])[:200],
            "license": str(manifest.get("license", "unknown"))[:100],
            "runtime_type": manifest["runtime_type"],
            "signature_state": sig_state,
            "state": initial_state,
            "package_checksum": pkg_checksum,
            "manifest_checksum": inspected["manifest_checksum"],
            "current_version": str(manifest["implementation_version"])[:64],
            "risk_level": str(manifest.get("risk_level", "low")),
            "permissions": manifest["permissions"],
            "sandbox_profile": str(manifest.get("sandbox_profile", "restricted")),
            "provenance": {"source": "local-package", "key_fingerprint": inspected["key_fingerprint"]},
            "revision": 1,
            "created_at": now,
            "updated_at": now,
        }
        self.repo.upsert_plugin(pkg)
        if initial_state == "quarantined":
            self.repo.add_quarantine({
                "quarantine_id": f"equar_{uuid.uuid4().hex[:12]}",
                "subject_kind": "plugin",
                "subject_id": plugin_id,
                "display_name": pkg["display_name"],
                "reason": "Missing signature; quarantined by default.",
                "signature_state": sig_state,
                "validation_failures": ["missing-signature"],
                "requested_permissions": pkg["permissions"],
                "package_checksum": pkg_checksum,
                "status": "quarantined",
                "created_at": now,
            })
            self._audit("plugin quarantined", "plugin", plugin_id, {"reason": "missing-signature"})
        else:
            self._audit("plugin installed", "plugin", plugin_id, {"version": pkg["current_version"], "state": "disabled"})
        return self.repo.get_plugin(plugin_id) or pkg

    def enable_plugin(self, plugin_id: str, *, expected_revision: int) -> dict[str, Any]:
        pkg = self.repo.get_plugin(plugin_id)
        if pkg is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        if pkg["revision"] != expected_revision:
            raise ValueError("Plugin revision conflict.")
        if pkg["state"] in {"quarantined", "revoked", "invalid", "uninstalled"}:
            raise PermissionError(f"Plugin '{plugin_id}' cannot be enabled from state '{pkg['state']}'.")
        if pkg["signature_state"] not in {"built-in-signature", "trusted-publisher-signature", "untrusted-valid-signature"}:
            raise PermissionError(f"Plugin '{plugin_id}' lacks a valid signature.")
        now = utc_now_iso()
        for perm in pkg["permissions"]:
            self.repo.grant_permission({
                "grant_id": f"egrant_{uuid.uuid4().hex[:12]}",
                "subject_kind": "plugin",
                "subject_id": plugin_id,
                "permission_name": perm,
                "scope": {"exact_plugin": plugin_id},
                "granted": True,
                "expires_at": None,
                "revoked_at": None,
                "created_at": now,
            })
        pkg["state"] = "enabled"
        pkg["updated_at"] = now
        self.repo.upsert_plugin(pkg)
        self._audit("plugin enabled", "plugin", plugin_id)
        return self.repo.get_plugin(plugin_id) or pkg

    def disable_plugin(self, plugin_id: str, *, expected_revision: int) -> dict[str, Any]:
        pkg = self.repo.get_plugin(plugin_id)
        if pkg is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        if pkg["revision"] != expected_revision:
            raise ValueError("Plugin revision conflict.")
        now = utc_now_iso()
        pkg["state"] = "disabled"
        pkg["updated_at"] = now
        self.repo.upsert_plugin(pkg)
        self.repo.revoke_all_permissions("plugin", plugin_id, now)
        self._audit("plugin disabled", "plugin", plugin_id)
        return self.repo.get_plugin(plugin_id) or pkg

    def revoke_plugin(self, plugin_id: str, *, expected_revision: int) -> dict[str, Any]:
        pkg = self.repo.get_plugin(plugin_id)
        if pkg is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        if pkg["revision"] != expected_revision:
            raise ValueError("Plugin revision conflict.")
        now = utc_now_iso()
        pkg["state"] = "revoked"
        pkg["updated_at"] = now
        self.repo.upsert_plugin(pkg)
        self.repo.revoke_all_permissions("plugin", plugin_id, now)
        self._audit("plugin revoked", "plugin", plugin_id)
        return self.repo.get_plugin(plugin_id) or pkg

    def update_plugin(
        self,
        plugin_id: str,
        *,
        package_bytes: bytes,
        approve_permission_expansion: bool = False,
    ) -> dict[str, Any]:
        old = self.repo.get_plugin(plugin_id)
        if old is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        inspected = self.inspect_plugin_package(package_bytes)
        new_manifest = inspected["manifest"]
        if new_manifest["plugin_id"] != plugin_id:
            raise ValueError("Update package plugin_id does not match existing plugin.")
        diff = diff_permission_expansion(
            old_permissions=old["permissions"],
            new_permissions=new_manifest["permissions"],
        )
        if diff["requires_new_approval"] and not approve_permission_expansion:
            raise PermissionError(
                f"Update expands permissions ({diff['added_permissions']}); explicit approval is required."
            )
        # Install disabled by default
        return self.install_plugin_package(package_bytes)

    def uninstall_plugin(self, plugin_id: str, *, expected_revision: int) -> dict[str, Any]:
        pkg = self.repo.get_plugin(plugin_id)
        if pkg is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        if pkg["revision"] != expected_revision:
            raise ValueError("Plugin revision conflict.")
        now = utc_now_iso()
        pkg["state"] = "uninstalled"
        pkg["updated_at"] = now
        self.repo.upsert_plugin(pkg)
        self.repo.revoke_all_permissions("plugin", plugin_id, now)
        self._audit("plugin uninstalled", "plugin", plugin_id)
        return self.repo.get_plugin(plugin_id) or pkg

    def record_plugin_crash(self, plugin_id: str) -> dict[str, Any]:
        pkg = self.repo.get_plugin(plugin_id)
        if pkg is None:
            raise LookupError(f"Plugin '{plugin_id}' not found.")
        count = self._crash_counts.get(plugin_id, 0) + 1
        self._crash_counts[plugin_id] = count
        now = utc_now_iso()
        if count >= MAX_CRASHES_BEFORE_QUARANTINE:
            pkg["state"] = "quarantined"
            self.repo.revoke_all_permissions("plugin", plugin_id, now)
            self.repo.add_quarantine({
                "quarantine_id": f"equar_{uuid.uuid4().hex[:12]}",
                "subject_kind": "plugin",
                "subject_id": plugin_id,
                "display_name": pkg["display_name"],
                "reason": f"Quarantined after {count} runtime crashes.",
                "signature_state": pkg["signature_state"],
                "validation_failures": ["repeated_runtime_crash"],
                "requested_permissions": pkg["permissions"],
                "package_checksum": pkg["package_checksum"],
                "status": "quarantined",
                "created_at": now,
            })
        else:
            pkg["state"] = "failed"
        pkg["updated_at"] = now
        self.repo.upsert_plugin(pkg)
        self._audit("plugin crashed", "plugin", plugin_id, {"crash_count": count, "state": pkg["state"]})
        return self.repo.get_plugin(plugin_id) or pkg
