"""
Permission Resolution (Step 48).
Maps agent/skill/target declarations to versioned permission actions and checks availability.
"""
from __future__ import annotations

from sovereign_backend.authorization.least_privilege import calculate_least_privilege_scopes
from sovereign_backend.authorization.models import (
    ApprovalGateKind,
    PermissionResolutionResult,
)
from sovereign_backend.authorization.permission_registry import get_permission_availability

_AGENT_PERM_TO_ACTIONS: dict[str, list[str]] = {
    "project-read": ["project.read"],
    "workspace-read": ["workspace.read"],
    "session-read": ["session.read"],
    "session-write": ["session.message.write"],
    "local-model-use": ["model.profile.read", "local-model.generate"],
    "provider-use": ["provider.catalog.read", "external-provider.generate"],
    "future-tool-invoke": ["future-tool.invoke"],
    "future-network-research": ["future-network.research"],
    "future-file-read": ["future-file.read"],
    "future-file-write": ["future-file.write"],
}


def resolve_permissions(
    *,
    skill_required_permissions: list[str],
    target_kind: str,
    plan_id: str,
    plan_step_id: str,
    project_id: str | None,
    target_id: str,
    profile_id: str | None,
    provider_id: str | None,
    sensitivity_category: str,
    step_risk_level: str,
    has_external_fallback: bool,
) -> PermissionResolutionResult:
    required: list[str] = ["plan.read", "plan-step.execute", "agent.invoke", "skill.invoke"]
    for sp in skill_required_permissions:
        mapped = _AGENT_PERM_TO_ACTIONS.get(sp, [sp])
        required.extend(mapped)

    if target_kind == "local-model-profile":
        required.append("local-model.generate")
    elif target_kind == "external-provider-model":
        required.append("external-provider.generate")

    # Deduplicate
    required = list(dict.fromkeys(required))

    unavailable: list[str] = []
    blocked: list[str] = []
    for perm in required:
        avail = get_permission_availability(perm)
        if avail == "blocked":
            blocked.append(perm)
        elif avail in ("future", "unavailable"):
            unavailable.append(perm)

    scopes = calculate_least_privilege_scopes(
        plan_id=plan_id,
        plan_step_id=plan_step_id,
        project_id=project_id,
        target_kind=target_kind,
        target_id=target_id,
        profile_id=profile_id,
        provider_id=provider_id,
    )

    gates: list[ApprovalGateKind] = []
    if target_kind == "external-provider-model":
        gates.extend(["external-data-transfer", "external-cost"])
    if has_external_fallback:
        gates.append("fallback-route")
    if step_risk_level in ("high", "critical"):
        gates.append("high-risk-output")
    if sensitivity_category in ("confidential", "credential-like", "regulated-or-high-risk"):
        gates.append("sensitive-data-use")

    gates = list(dict.fromkeys(gates))

    return PermissionResolutionResult(
        required_permissions=required,
        optional_permissions=[],
        unavailable_permissions=unavailable,
        blocked_permissions=blocked,
        resource_scopes=scopes,
        human_approval_requirements=gates,
    )
