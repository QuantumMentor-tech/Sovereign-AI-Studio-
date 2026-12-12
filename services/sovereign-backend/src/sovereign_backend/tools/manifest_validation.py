"""
Full static tool manifest validation for Step 51.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.tools.manifest_schema import validate_schema_definition
from sovereign_backend.tools.models import (
    CANCELLATION_POLICIES,
    EXECUTOR_KINDS,
    GLOBAL_MAX_TIMEOUT_SECONDS,
    IDEMPOTENCY_MODES,
    RISK_LEVELS,
    ROLLBACK_SUPPORT_MODES,
    SANDBOX_PROFILES,
    SIDE_EFFECT_CLASSES,
    TOOL_CAPABILITIES,
    TOOL_CATEGORIES,
    TOOL_PERMISSIONS,
    TOOL_STATES,
)
from sovereign_backend.tools.protocol import validate_tool_id
from sovereign_backend.tools.protocol_versions import (
    check_protocol_compatibility,
    parse_semver,
)

REQUIRED_MANIFEST_FIELDS: tuple[str, ...] = (
    "tool_id",
    "display_name",
    "description",
    "tool_protocol_version",
    "manifest_version",
    "implementation_version",
    "category",
    "status",
    "capabilities",
    "required_permissions",
    "optional_permissions",
    "risk_level",
    "side_effect_class",
    "sandbox_profile",
    "input_schema",
    "output_schema",
    "timeout_policy",
    "cancellation_policy",
    "idempotency",
    "rollback_support",
    "audit_policy",
    "observability_policy",
    "executor_kind",
    "created_by",
)


def validate_tool_manifest(manifest: dict[str, Any]) -> list[str]:
    """Validate manifest and return list of error strings (empty if valid)."""
    errors: list[str] = []
    for req in REQUIRED_MANIFEST_FIELDS:
        if req not in manifest:
            errors.append(f"Missing required field '{req}'.")
    if errors:
        return errors

    try:
        validate_tool_id(str(manifest["tool_id"]))
    except Exception as exc:
        errors.append(str(exc))

    try:
        check_protocol_compatibility(str(manifest["tool_protocol_version"]))
        parse_semver(str(manifest["manifest_version"]))
        parse_semver(str(manifest["implementation_version"]))
    except Exception as exc:
        errors.append(str(exc))

    if manifest["category"] not in TOOL_CATEGORIES:
        errors.append(f"Unknown category '{manifest['category']}'.")
    if manifest["status"] not in TOOL_STATES:
        errors.append(f"Unknown status '{manifest['status']}'.")
    if manifest["risk_level"] not in RISK_LEVELS:
        errors.append(f"Unknown risk_level '{manifest['risk_level']}'.")
    if manifest["side_effect_class"] not in SIDE_EFFECT_CLASSES:
        errors.append(f"Unknown side_effect_class '{manifest['side_effect_class']}'.")
    if manifest["sandbox_profile"] not in SANDBOX_PROFILES:
        errors.append(f"Unknown sandbox_profile '{manifest['sandbox_profile']}'.")
    if manifest["idempotency"] not in IDEMPOTENCY_MODES:
        errors.append(f"Unknown idempotency '{manifest['idempotency']}'.")
    if manifest["rollback_support"] not in ROLLBACK_SUPPORT_MODES:
        errors.append(f"Unknown rollback_support '{manifest['rollback_support']}'.")
    if manifest["cancellation_policy"] not in CANCELLATION_POLICIES:
        errors.append(f"Unknown cancellation_policy '{manifest['cancellation_policy']}'.")
    if manifest["executor_kind"] not in EXECUTOR_KINDS:
        errors.append(f"Unknown executor_kind '{manifest['executor_kind']}'.")

    for cap in manifest.get("capabilities") or []:
        if cap not in TOOL_CAPABILITIES:
            errors.append(f"Unknown capability '{cap}'.")
    for perm in (manifest.get("required_permissions") or []) + (manifest.get("optional_permissions") or []):
        if perm not in TOOL_PERMISSIONS:
            errors.append(f"Unknown permission '{perm}'.")

    tp = manifest.get("timeout_policy")
    if not isinstance(tp, dict):
        errors.append("timeout_policy must be an object.")
    else:
        max_t = tp.get("maximum_timeout_seconds", 0)
        def_t = tp.get("default_timeout_seconds", 0)
        if not isinstance(max_t, int) or max_t <= 0 or max_t > GLOBAL_MAX_TIMEOUT_SECONDS:
            errors.append(f"maximum_timeout_seconds must be 1..{GLOBAL_MAX_TIMEOUT_SECONDS}.")
        if not isinstance(def_t, int) or def_t <= 0 or def_t > max_t:
            errors.append("default_timeout_seconds must be 1..maximum_timeout_seconds.")

    try:
        validate_schema_definition(manifest["input_schema"], is_output=False)
    except Exception as exc:
        errors.append(f"input_schema invalid: {exc}")

    try:
        validate_schema_definition(manifest["output_schema"], is_output=True)
    except Exception as exc:
        errors.append(f"output_schema invalid: {exc}")

    return errors
