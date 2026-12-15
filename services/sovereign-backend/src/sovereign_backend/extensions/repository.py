"""
SQLite repository for Step 57 MCP servers, plugins, permissions, quarantine, and audit events.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection


class ExtensionsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn

    # ── MCP Servers ──────────────────────────────────────────────────────────

    def upsert_mcp_server(self, srv: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_mcp_servers (
                    mcp_server_id, display_name, description, protocol_version, transport_type,
                    trust_state, lifecycle_state, capabilities_json, tool_count, resource_count,
                    prompt_count, permission_profile_json, sandbox_profile, provenance_json,
                    remote_origin, revision, created_at, updated_at, last_connected_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(mcp_server_id) DO UPDATE SET
                    trust_state = excluded.trust_state,
                    lifecycle_state = excluded.lifecycle_state,
                    capabilities_json = excluded.capabilities_json,
                    tool_count = excluded.tool_count,
                    resource_count = excluded.resource_count,
                    prompt_count = excluded.prompt_count,
                    revision = sovereign_mcp_servers.revision + 1,
                    updated_at = excluded.updated_at,
                    last_connected_at = COALESCE(excluded.last_connected_at, sovereign_mcp_servers.last_connected_at)
                """,
                (
                    srv["mcp_server_id"], srv["display_name"], srv["description"],
                    srv["protocol_version"], srv["transport_type"], srv["trust_state"],
                    srv["lifecycle_state"], json.dumps(srv["capabilities"]),
                    srv["tool_count"], srv["resource_count"], srv["prompt_count"],
                    json.dumps(srv["permission_profile"]), srv["sandbox_profile"],
                    json.dumps(srv["provenance"]), srv.get("remote_origin"),
                    srv["revision"], srv["created_at"], srv["updated_at"],
                    srv.get("last_connected_at"),
                ),
            )
            conn.commit()

    def get_mcp_server(self, server_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_mcp_servers WHERE mcp_server_id = ?",
                (server_id,),
            ).fetchone()
            return self._row_to_mcp(r) if r else None

    def list_mcp_servers(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_mcp_servers ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_mcp(r) for r in rows]

    def replace_mcp_tools(self, server_id: str, tools: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sovereign_mcp_tools WHERE mcp_server_id = ?", (server_id,))
            for t in tools:
                conn.execute(
                    """
                    INSERT INTO sovereign_mcp_tools (
                        normalized_tool_id, mcp_server_id, remote_tool_name, description,
                        input_schema_json, risk_level, required_permissions_json, enabled, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        t["normalized_tool_id"], server_id, t["remote_tool_name"],
                        t["description"], json.dumps(t["input_schema"]), t["risk_level"],
                        json.dumps(t["required_permissions"]), 1 if t.get("enabled") else 0,
                        t["created_at"],
                    ),
                )
            conn.commit()

    def list_mcp_tools(self, server_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_mcp_tools WHERE mcp_server_id = ? ORDER BY normalized_tool_id",
                (server_id,),
            ).fetchall()
            return [
                {
                    "normalized_tool_id": r["normalized_tool_id"],
                    "mcp_server_id": r["mcp_server_id"],
                    "remote_tool_name": r["remote_tool_name"],
                    "description": r["description"],
                    "input_schema": json.loads(r["input_schema_json"]),
                    "risk_level": r["risk_level"],
                    "required_permissions": json.loads(r["required_permissions_json"]),
                    "enabled": bool(r["enabled"]),
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    def replace_mcp_resources(self, server_id: str, resources: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sovereign_mcp_resources WHERE mcp_server_id = ?", (server_id,))
            for r in resources:
                conn.execute(
                    """
                    INSERT INTO sovereign_mcp_resources (
                        resource_id, mcp_server_id, uri, name, resource_class, mime_type, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r["resource_id"], server_id, r["uri"], r["name"],
                        r["resource_class"], r.get("mime_type"), r["created_at"],
                    ),
                )
            conn.commit()

    def list_mcp_resources(self, server_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_mcp_resources WHERE mcp_server_id = ? ORDER BY name",
                (server_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def replace_mcp_prompts(self, server_id: str, prompts: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sovereign_mcp_prompts WHERE mcp_server_id = ?", (server_id,))
            for p in prompts:
                conn.execute(
                    """
                    INSERT INTO sovereign_mcp_prompts (
                        prompt_id, mcp_server_id, name, description, arguments_json, untrusted_external, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        p["prompt_id"], server_id, p["name"], p["description"],
                        json.dumps(p["arguments"]), 1, p["created_at"],
                    ),
                )
            conn.commit()

    def list_mcp_prompts(self, server_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_mcp_prompts WHERE mcp_server_id = ? ORDER BY name",
                (server_id,),
            ).fetchall()
            return [
                {
                    "prompt_id": r["prompt_id"],
                    "mcp_server_id": r["mcp_server_id"],
                    "name": r["name"],
                    "description": r["description"],
                    "arguments": json.loads(r["arguments_json"]),
                    "untrusted_external": bool(r["untrusted_external"]),
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    # ── Plugins ──────────────────────────────────────────────────────────────

    def upsert_plugin(self, pkg: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_plugin_packages (
                    plugin_id, display_name, description, publisher, license, runtime_type,
                    signature_state, state, package_checksum, manifest_checksum, current_version,
                    risk_level, permissions_json, sandbox_profile, provenance_json,
                    revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(plugin_id) DO UPDATE SET
                    signature_state = excluded.signature_state,
                    state = excluded.state,
                    package_checksum = excluded.package_checksum,
                    manifest_checksum = excluded.manifest_checksum,
                    current_version = excluded.current_version,
                    permissions_json = excluded.permissions_json,
                    revision = sovereign_plugin_packages.revision + 1,
                    updated_at = excluded.updated_at
                """,
                (
                    pkg["plugin_id"], pkg["display_name"], pkg["description"],
                    pkg["publisher"], pkg["license"], pkg["runtime_type"],
                    pkg["signature_state"], pkg["state"], pkg["package_checksum"],
                    pkg["manifest_checksum"], pkg["current_version"], pkg["risk_level"],
                    json.dumps(pkg["permissions"]), pkg["sandbox_profile"],
                    json.dumps(pkg["provenance"]), pkg["revision"],
                    pkg["created_at"], pkg["updated_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_plugin_versions (
                    plugin_version_id, plugin_id, implementation_version, package_checksum,
                    manifest_checksum, permissions_json, installed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"pv_{uuid.uuid4().hex[:12]}",
                    pkg["plugin_id"], pkg["current_version"], pkg["package_checksum"],
                    pkg["manifest_checksum"], json.dumps(pkg["permissions"]), pkg["updated_at"],
                ),
            )
            conn.commit()

    def get_plugin(self, plugin_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_plugin_packages WHERE plugin_id = ?",
                (plugin_id,),
            ).fetchone()
            return self._row_to_plugin(r) if r else None

    def list_plugins(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_plugin_packages ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [self._row_to_plugin(r) for r in rows]

    def list_plugin_versions(self, plugin_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_plugin_versions WHERE plugin_id = ? ORDER BY installed_at DESC",
                (plugin_id,),
            ).fetchall()
            return [
                {
                    "plugin_version_id": r["plugin_version_id"],
                    "plugin_id": r["plugin_id"],
                    "implementation_version": r["implementation_version"],
                    "package_checksum": r["package_checksum"],
                    "manifest_checksum": r["manifest_checksum"],
                    "permissions": json.loads(r["permissions_json"]),
                    "installed_at": r["installed_at"],
                }
                for r in rows
            ]

    # ── Permissions, Quarantine & Audit ──────────────────────────────────────

    def grant_permission(self, grant: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_extension_permissions (
                    grant_id, subject_kind, subject_id, permission_name, scope_json,
                    granted, expires_at, revoked_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    grant["grant_id"], grant["subject_kind"], grant["subject_id"],
                    grant["permission_name"], json.dumps(grant.get("scope", {})),
                    1 if grant.get("granted", True) else 0,
                    grant.get("expires_at"), grant.get("revoked_at"), grant["created_at"],
                ),
            )
            conn.commit()

    def revoke_all_permissions(self, subject_kind: str, subject_id: str, revoked_at: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_extension_permissions
                SET granted = 0, revoked_at = ?
                WHERE subject_kind = ? AND subject_id = ? AND revoked_at IS NULL
                """,
                (revoked_at, subject_kind, subject_id),
            )
            conn.commit()

    def list_permissions(self, subject_kind: str, subject_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_extension_permissions WHERE subject_kind = ? AND subject_id = ? ORDER BY created_at DESC",
                (subject_kind, subject_id),
            ).fetchall()
            return [
                {
                    "grant_id": r["grant_id"],
                    "subject_kind": r["subject_kind"],
                    "subject_id": r["subject_id"],
                    "permission_name": r["permission_name"],
                    "scope": json.loads(r["scope_json"]),
                    "granted": bool(r["granted"]),
                    "expires_at": r["expires_at"],
                    "revoked_at": r["revoked_at"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    def add_quarantine(self, rec: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_extension_quarantine_records (
                    quarantine_id, subject_kind, subject_id, display_name, reason,
                    signature_state, validation_failures_json, requested_permissions_json,
                    package_checksum, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["quarantine_id"], rec["subject_kind"], rec["subject_id"],
                    rec["display_name"], rec["reason"], rec["signature_state"],
                    json.dumps(rec.get("validation_failures", [])),
                    json.dumps(rec.get("requested_permissions", [])),
                    rec.get("package_checksum", ""), rec.get("status", "quarantined"),
                    rec["created_at"],
                ),
            )
            conn.commit()

    def list_quarantine(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_extension_quarantine_records ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            return [
                {
                    "quarantine_id": r["quarantine_id"],
                    "subject_kind": r["subject_kind"],
                    "subject_id": r["subject_id"],
                    "display_name": r["display_name"],
                    "reason": r["reason"],
                    "signature_state": r["signature_state"],
                    "validation_failures": json.loads(r["validation_failures_json"]),
                    "requested_permissions": json.loads(r["requested_permissions_json"]),
                    "package_checksum": r["package_checksum"],
                    "status": r["status"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    def add_audit_event(self, ev: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_extension_audit_events (
                    audit_event_id, event_type, subject_kind, subject_id, metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    ev["audit_event_id"], ev["event_type"], ev["subject_kind"],
                    ev["subject_id"], json.dumps(ev.get("metadata", {})), ev["created_at"],
                ),
            )
            conn.commit()

    def list_audit_events(self, *, limit: int = 100) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_extension_audit_events ORDER BY created_at DESC LIMIT ?",
                (min(max(1, limit), 500),),
            ).fetchall()
            return [
                {
                    "audit_event_id": r["audit_event_id"],
                    "event_type": r["event_type"],
                    "subject_kind": r["subject_kind"],
                    "subject_id": r["subject_id"],
                    "metadata": json.loads(r["metadata_json"]),
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    def recover_on_startup(self, now_iso: str) -> int:
        with self._connect() as conn:
            c1 = conn.execute(
                "UPDATE sovereign_mcp_sessions SET state = 'disconnected', ended_at = ? WHERE state IN ('connecting', 'connected')",
                (now_iso,),
            ).rowcount or 0
            c2 = conn.execute(
                "UPDATE sovereign_mcp_servers SET lifecycle_state = 'disconnected', updated_at = ? WHERE lifecycle_state IN ('connecting', 'connected')",
                (now_iso,),
            ).rowcount or 0
            c3 = conn.execute(
                "UPDATE sovereign_extension_runtime_sessions SET state = 'stopped', stopped_at = ? WHERE state = 'running'",
                (now_iso,),
            ).rowcount or 0
            conn.commit()
            return c1 + c2 + c3

    @staticmethod
    def _row_to_mcp(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "mcp_server_id": r["mcp_server_id"],
            "display_name": r["display_name"],
            "description": r["description"],
            "protocol_version": r["protocol_version"],
            "transport_type": r["transport_type"],
            "trust_state": r["trust_state"],
            "lifecycle_state": r["lifecycle_state"],
            "capabilities": json.loads(r["capabilities_json"]),
            "tool_count": r["tool_count"],
            "resource_count": r["resource_count"],
            "prompt_count": r["prompt_count"],
            "permission_profile": json.loads(r["permission_profile_json"]),
            "sandbox_profile": r["sandbox_profile"],
            "provenance": json.loads(r["provenance_json"]),
            "remote_origin": r["remote_origin"],
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
            "last_connected_at": r["last_connected_at"],
        }

    @staticmethod
    def _row_to_plugin(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "plugin_id": r["plugin_id"],
            "display_name": r["display_name"],
            "description": r["description"],
            "publisher": r["publisher"],
            "license": r["license"],
            "runtime_type": r["runtime_type"],
            "signature_state": r["signature_state"],
            "state": r["state"],
            "package_checksum": r["package_checksum"],
            "manifest_checksum": r["manifest_checksum"],
            "current_version": r["current_version"],
            "risk_level": r["risk_level"],
            "permissions": json.loads(r["permissions_json"]),
            "sandbox_profile": r["sandbox_profile"],
            "provenance": json.loads(r["provenance_json"]),
            "revision": r["revision"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }
