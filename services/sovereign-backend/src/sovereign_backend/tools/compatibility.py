"""
Tool compatibility evaluation for Step 51.
"""
from __future__ import annotations

import json
import uuid
from typing import Any

from sovereign_backend.tools.models import (
    ACTIVE_CAPABILITIES_STEP51,
    ACTIVE_PERMISSIONS_STEP51,
    ToolCompatibilityRecord,
    utc_now_iso,
)
from sovereign_backend.tools.protocol_versions import check_protocol_compatibility


def evaluate_tool_compatibility(manifest: dict[str, Any]) -> ToolCompatibilityRecord:
    reasons: list[str] = []
    status = "compatible"

    try:
        check_protocol_compatibility(str(manifest.get("tool_protocol_version", "")))
    except Exception as exc:
        status = "incompatible"
        reasons.append(str(exc))

    if manifest.get("executor_kind") != "built-in-python":
        status = "incompatible"
        reasons.append(f"Executor kind '{manifest.get('executor_kind')}' is not active in Step 51.")

    for cap in manifest.get("capabilities") or []:
        if cap not in ACTIVE_CAPABILITIES_STEP51:
            status = "incompatible"
            reasons.append(f"Capability '{cap}' is future/unavailable in Step 51.")

    for perm in manifest.get("required_permissions") or []:
        if perm not in ACTIVE_PERMISSIONS_STEP51:
            status = "incompatible"
            reasons.append(f"Permission '{perm}' is future/unavailable in Step 51.")

    if manifest.get("risk_level") == "critical":
        status = "incompatible"
        reasons.append("Critical risk tools are blocked.")

    return ToolCompatibilityRecord(
        compatibility_id=f"toolcompat_{uuid.uuid4().hex[:12]}",
        tool_id=str(manifest.get("tool_id", "")),
        version=str(manifest.get("implementation_version", "")),
        status=status,
        reasons_json=json.dumps(reasons),
        evaluated_at=utc_now_iso(),
    )
