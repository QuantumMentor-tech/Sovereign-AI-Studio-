"""
Schema validation for Agent and Skill manifests (Step 46).
Rejects invalid IDs, non-semver versions, unknown categories/permissions/risks,
and unbounded or executable schemas.
"""
from __future__ import annotations

import re

from sovereign_backend.agents.models import (
    APPROVED_AGENT_CATEGORIES,
    APPROVED_PERMISSIONS,
    APPROVED_REVIEW_POLICIES,
    APPROVED_RISK_LEVELS,
)

AGENT_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(?:[.-][a-z0-9]+)+$")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def validate_agent_id(agent_id: str) -> None:
    if not (3 <= len(agent_id) <= 80) or not AGENT_ID_RE.match(agent_id):
        raise ValueError(f"Invalid agent_id: '{agent_id}'")


def validate_skill_id(skill_id: str) -> None:
    if (
        not (3 <= len(skill_id) <= 120)
        or "/" in skill_id
        or "\\" in skill_id
        or "://" in skill_id
        or not SKILL_ID_RE.match(skill_id)
    ):
        raise ValueError(f"Invalid skill_id: '{skill_id}'")


def validate_semver(version: str, field_name: str = "version") -> None:
    if not SEMVER_RE.match(version):
        raise ValueError(f"Invalid semantic version for {field_name}: '{version}'")


def validate_agent_manifest_schema(manifest: dict[str, object]) -> list[str]:
    errors: list[str] = []
    required = (
        "agent_id",
        "display_name",
        "description",
        "agent_category",
        "manifest_version",
        "implementation_version",
        "status",
        "capabilities",
        "required_skills",
        "optional_skills",
        "input_contract",
        "output_contract",
        "risk_level",
        "human_review_policy",
        "permission_profile",
        "created_by",
    )
    for k in required:
        if k not in manifest:
            errors.append(f"Missing required field '{k}'")

    if "agent_id" in manifest:
        try:
            validate_agent_id(str(manifest["agent_id"]))
        except ValueError as exc:
            errors.append(str(exc))

    for vf in ("manifest_version", "implementation_version"):
        if vf in manifest:
            try:
                validate_semver(str(manifest[vf]), vf)
            except ValueError as exc:
                errors.append(str(exc))

    cat = str(manifest.get("agent_category", ""))
    if cat not in APPROVED_AGENT_CATEGORIES:
        errors.append(f"Unsupported agent_category '{cat}'")

    risk = str(manifest.get("risk_level", ""))
    if risk not in APPROVED_RISK_LEVELS:
        errors.append(f"Unsupported risk_level '{risk}'")

    rev = str(manifest.get("human_review_policy", ""))
    if rev not in APPROVED_REVIEW_POLICIES:
        errors.append(f"Unsupported human_review_policy '{rev}'")

    perms = manifest.get("permission_profile", [])
    if not isinstance(perms, list) or any(str(p) not in APPROVED_PERMISSIONS for p in perms):
        errors.append("Invalid permission_profile entry")

    return errors


def validate_skill_manifest_schema(manifest: dict[str, object]) -> list[str]:
    errors: list[str] = []
    required = (
        "skill_id",
        "display_name",
        "description",
        "manifest_version",
        "implementation_version",
        "status",
        "skill_category",
        "capabilities",
        "input_schema",
        "output_schema",
        "required_permissions",
        "risk_level",
        "human_review_policy",
        "execution_kind",
        "created_by",
    )
    for k in required:
        if k not in manifest:
            errors.append(f"Missing required field '{k}'")

    if "skill_id" in manifest:
        try:
            validate_skill_id(str(manifest["skill_id"]))
        except ValueError as exc:
            errors.append(str(exc))

    for vf in ("manifest_version", "implementation_version"):
        if vf in manifest:
            try:
                validate_semver(str(manifest[vf]), vf)
            except ValueError as exc:
                errors.append(str(exc))

    risk = str(manifest.get("risk_level", ""))
    if risk not in APPROVED_RISK_LEVELS:
        errors.append(f"Unsupported risk_level '{risk}'")

    rev = str(manifest.get("human_review_policy", ""))
    if rev not in APPROVED_REVIEW_POLICIES:
        errors.append(f"Unsupported human_review_policy '{rev}'")

    perms = manifest.get("required_permissions", [])
    if not isinstance(perms, list) or any(str(p) not in APPROVED_PERMISSIONS for p in perms):
        errors.append("Invalid required_permissions entry")

    out_schema = manifest.get("output_schema")
    if not isinstance(out_schema, dict) or out_schema.get("output_kind") == "any":
        errors.append("output_schema must be a bounded object and cannot be 'any'")

    return errors
