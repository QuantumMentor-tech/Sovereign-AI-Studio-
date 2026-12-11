"""
Least-Privilege Scope Calculator (Step 48).
Grants only the exact narrow resources required by one approved plan step.
"""
from __future__ import annotations

from sovereign_backend.authorization.models import ResourceScope
from sovereign_backend.authorization.resource_scopes import validate_resource_scope


def calculate_least_privilege_scopes(
    *,
    plan_id: str,
    plan_step_id: str,
    project_id: str | None,
    target_kind: str,
    target_id: str,
    profile_id: str | None = None,
    provider_id: str | None = None,
) -> list[ResourceScope]:
    scopes: list[ResourceScope] = [
        ResourceScope(
            resource_kind="plan",
            resource_id=plan_id,
            ownership_constraint=project_id or "single-plan",
            access_boundary="read-only",
        ),
        ResourceScope(
            resource_kind="plan-step",
            resource_id=plan_step_id,
            ownership_constraint=plan_id,
            access_boundary="single-step-execution",
        ),
    ]
    if project_id:
        scopes.append(
            ResourceScope(
                resource_kind="project",
                resource_id=project_id,
                ownership_constraint=project_id,
                access_boundary="read-only",
            )
        )
    if target_kind == "local-model-profile" and (profile_id or target_id):
        scopes.append(
            ResourceScope(
                resource_kind="model-profile",
                resource_id=profile_id or target_id,
                ownership_constraint=project_id or "local",
                access_boundary="generate-once",
            )
        )
    elif target_kind == "external-provider-model" and (provider_id or target_id):
        scopes.append(
            ResourceScope(
                resource_kind="provider",
                resource_id=provider_id or target_id,
                ownership_constraint="explicit-consent-required",
                access_boundary="single-approved-request",
            )
        )
    for sc in scopes:
        validate_resource_scope(sc)
    return scopes
