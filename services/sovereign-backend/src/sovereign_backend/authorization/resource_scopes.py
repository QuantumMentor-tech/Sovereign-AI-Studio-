"""
Resource Scope definitions and validation (Step 48).
Rejects whole-filesystem, arbitrary-DB, or cross-project wildcard scopes.
"""
from __future__ import annotations

from sovereign_backend.authorization.models import ResourceKind, ResourceScope

APPROVED_RESOURCE_KINDS: frozenset[str] = frozenset(
    {
        "project",
        "workspace",
        "session",
        "model",
        "model-profile",
        "provider",
        "provider-model",
        "registry-record",
        "plan",
        "plan-step",
        "generated-output",
        "future-artifact",
    }
)


def validate_resource_scope(scope: ResourceScope) -> None:
    if scope.resource_kind not in APPROVED_RESOURCE_KINDS:
        raise ValueError(f"Unsupported resource_kind '{scope.resource_kind}'.")
    if not scope.resource_id or scope.resource_id == "*" or "all" == scope.resource_id.lower():
        raise ValueError(f"Wildcard resource_id '{scope.resource_id}' is prohibited.")
