"""
Manifest validation helpers (Step 46).
"""
from __future__ import annotations

from sovereign_backend.agents.manifest_schema import (
    validate_agent_manifest_schema,
    validate_skill_manifest_schema,
)


def validate_agent_manifest(manifest: dict[str, object]) -> tuple[bool, list[str]]:
    errors = validate_agent_manifest_schema(manifest)
    return len(errors) == 0, errors


def validate_skill_manifest(manifest: dict[str, object]) -> tuple[bool, list[str]]:
    errors = validate_skill_manifest_schema(manifest)
    return len(errors) == 0, errors
