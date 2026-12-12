"""
Unified Tool Registry for Step 51.
Loads static built-in manifests, validates schemas & checksums, detects duplicates,
keeps tools disabled by default, and evaluates compatibility.
"""
from __future__ import annotations

import json
import uuid
from typing import Any

from sovereign_backend.tools.compatibility import evaluate_tool_compatibility
from sovereign_backend.tools.manifest_checksums import (
    canonical_manifest_json,
    compute_manifest_checksum,
)
from sovereign_backend.tools.manifest_loader import load_static_manifests
from sovereign_backend.tools.manifest_validation import validate_tool_manifest
from sovereign_backend.tools.models import (
    ToolCompatibilityRecord,
    ToolDefinitionRecord,
    ToolEnableStateRecord,
    ToolValidationRecord,
    ToolVersionRecord,
    utc_now_iso,
)
from sovereign_backend.tools.protocol_versions import TOOL_PROTOCOL_VERSION
from sovereign_backend.tools.repository import ToolRepository


class ToolRegistry:
    def __init__(self, repo: ToolRepository) -> None:
        self.repo = repo
        self._manifests: dict[str, dict[str, Any]] = {}
        self._invalid_count: int = 0

    def initialize(self, *, manifests: list[dict[str, Any]] | None = None) -> None:
        loaded = manifests if manifests is not None else load_static_manifests()
        seen_ids: set[str] = set()
        seen_versions: set[tuple[str, str]] = set()
        self._invalid_count = 0

        for manifest in loaded:
            tool_id = str(manifest.get("tool_id", ""))
            version = str(manifest.get("implementation_version", "0.0.0"))
            errors = validate_tool_manifest(manifest)

            if tool_id in seen_ids:
                errors.append(f"Duplicate tool_id '{tool_id}'.")
            if (tool_id, version) in seen_versions:
                errors.append(f"Duplicate version '{version}' for '{tool_id}'.")

            checksum = compute_manifest_checksum(manifest)
            existing_ver = self.repo.get_version(tool_id, version) if tool_id and version else None
            checksum_matched = existing_ver is None or existing_ver.manifest_checksum == checksum
            if not checksum_matched:
                errors.append("Manifest checksum mismatch against released immutable version.")

            valid = len(errors) == 0
            now = utc_now_iso()
            self.repo.record_validation(
                ToolValidationRecord(
                    validation_id=f"toolval_{uuid.uuid4().hex[:12]}",
                    tool_id=tool_id or "unknown",
                    version=version,
                    valid=valid,
                    checksum_matched=checksum_matched,
                    errors_json=json.dumps(errors),
                    validated_at=now,
                )
            )

            if not valid:
                self._invalid_count += 1
                continue

            seen_ids.add(tool_id)
            seen_versions.add((tool_id, version))
            self._manifests[tool_id] = manifest

            enable_state = self.repo.get_enable_state(tool_id)
            status = "available" if (enable_state and enable_state.enabled) else "disabled"

            self.repo.upsert_definition(
                ToolDefinitionRecord(
                    tool_id=tool_id,
                    display_name=manifest["display_name"],
                    description=manifest["description"],
                    category=manifest["category"],
                    current_version=version,
                    status=status,
                    risk_level=manifest["risk_level"],
                    side_effect_class=manifest["side_effect_class"],
                    created_by=manifest["created_by"],
                    created_at=now,
                    updated_at=now,
                )
            )
            self.repo.insert_version_if_missing(
                ToolVersionRecord(
                    tool_version_id=f"toolver_{uuid.uuid4().hex[:12]}",
                    tool_id=tool_id,
                    version=version,
                    protocol_version=manifest["tool_protocol_version"],
                    manifest_json=canonical_manifest_json(manifest),
                    manifest_checksum=checksum,
                    status="active",
                    created_at=now,
                    superseded_at=None,
                )
            )

    def list_tools(self) -> list[dict[str, Any]]:
        defs = self.repo.list_definitions()
        out: list[dict[str, Any]] = []
        for d in defs:
            en = self.repo.get_enable_state(d.tool_id)
            manifest = self._manifests.get(d.tool_id, {})
            out.append({
                "tool_id": d.tool_id,
                "display_name": d.display_name,
                "description": d.description,
                "category": d.category,
                "current_version": d.current_version,
                "protocol_version": manifest.get("tool_protocol_version", TOOL_PROTOCOL_VERSION),
                "status": d.status,
                "enabled": en.enabled if en else False,
                "revision": en.revision if en else 1,
                "risk_level": d.risk_level,
                "side_effect_class": d.side_effect_class,
                "sandbox_profile": manifest.get("sandbox_profile", "unavailable"),
                "capabilities": manifest.get("capabilities", []),
                "required_permissions": manifest.get("required_permissions", []),
                "idempotency": manifest.get("idempotency", "unknown"),
                "rollback_support": manifest.get("rollback_support", "unknown"),
                "cancellation_policy": manifest.get("cancellation_policy", "unsupported"),
                "timeout_policy": manifest.get("timeout_policy", {}),
                "created_by": d.created_by,
            })
        return out

    def get_tool(self, tool_id: str) -> dict[str, Any] | None:
        for item in self.list_tools():
            if item["tool_id"] == tool_id:
                item["manifest"] = self._manifests.get(tool_id)
                return item
        return None

    def get_manifest(self, tool_id: str) -> dict[str, Any] | None:
        return self._manifests.get(tool_id)

    def list_versions(self, tool_id: str) -> list[ToolVersionRecord]:
        return self.repo.list_versions(tool_id)

    def evaluate_compatibility(self, tool_id: str) -> ToolCompatibilityRecord:
        manifest = self._manifests.get(tool_id)
        if manifest is None:
            raise LookupError(f"Tool '{tool_id}' not found in registry.")
        rec = evaluate_tool_compatibility(manifest)
        self.repo.record_compatibility(rec)
        return rec

    def validate_tool(self, tool_id: str) -> ToolValidationRecord:
        manifest = self._manifests.get(tool_id)
        if manifest is None:
            raise LookupError(f"Tool '{tool_id}' not found in registry.")
        errors = validate_tool_manifest(manifest)
        version = str(manifest["implementation_version"])
        checksum = compute_manifest_checksum(manifest)
        existing_ver = self.repo.get_version(tool_id, version)
        checksum_matched = existing_ver is None or existing_ver.manifest_checksum == checksum
        if not checksum_matched:
            errors.append("Manifest checksum mismatch.")
        rec = ToolValidationRecord(
            validation_id=f"toolval_{uuid.uuid4().hex[:12]}",
            tool_id=tool_id,
            version=version,
            valid=len(errors) == 0,
            checksum_matched=checksum_matched,
            errors_json=json.dumps(errors),
            validated_at=utc_now_iso(),
        )
        self.repo.record_validation(rec)
        return rec

    def enable_tool(self, tool_id: str, *, expected_revision: int, updated_by: str = "user") -> ToolEnableStateRecord:
        if tool_id not in self._manifests:
            raise LookupError(f"Tool '{tool_id}' not found.")
        return self.repo.set_enable_state(
            tool_id,
            enabled=True,
            expected_revision=expected_revision,
            updated_by=updated_by,
            updated_at=utc_now_iso(),
        )

    def disable_tool(self, tool_id: str, *, expected_revision: int, updated_by: str = "user") -> ToolEnableStateRecord:
        if tool_id not in self._manifests:
            raise LookupError(f"Tool '{tool_id}' not found.")
        return self.repo.set_enable_state(
            tool_id,
            enabled=False,
            expected_revision=expected_revision,
            updated_by=updated_by,
            updated_at=utc_now_iso(),
        )

    def get_health(self) -> dict[str, Any]:
        tools = self.list_tools()
        enabled_count = sum(1 for t in tools if t["enabled"])
        unavailable_count = sum(1 for t in tools if t["status"] in {"unavailable", "invalid", "future"})
        return {
            "protocol_version": TOOL_PROTOCOL_VERSION,
            "total_tools": len(tools),
            "enabled_tools": enabled_count,
            "valid_tools": len(tools),
            "invalid_tools": self._invalid_count,
            "unavailable_tools": unavailable_count,
            "health_status": "healthy" if self._invalid_count == 0 else "degraded",
        }
