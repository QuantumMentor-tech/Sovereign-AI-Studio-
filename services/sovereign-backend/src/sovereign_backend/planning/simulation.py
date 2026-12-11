"""
Non-executing plan simulator (Step 45).
Evaluates dependency order, route availability, checkpoints, and blocked steps
without executing steps, loading models, or invoking providers/tools.
"""
from __future__ import annotations

from sovereign_backend.planning.models import ExecutionPlanRecord, PlanSimulationReport
from sovereign_backend.planning.validation import validate_execution_plan
from sovereign_backend.provider_security import ProviderSecurityService


def simulate_execution_plan(
    plan: ExecutionPlanRecord,
    *,
    provider_security: ProviderSecurityService | None = None,
) -> PlanSimulationReport:
    overall, findings, topo_order = validate_execution_plan(
        plan, provider_security=provider_security
    )

    blocked_ids = [f.step_id for f in findings if f.result == "blocked" and f.step_id]
    unavailable_routes = [
        s.plan_step_id
        for s in plan.steps
        if s.state != "removed" and s.preferred_route_type in ("future-specialist-agent", "unsupported")
    ]
    missing_caps = [
        f"{s.plan_step_id}:{cap}"
        for s in plan.steps
        if s.state != "removed"
        for cap in s.required_capabilities
        if cap in ("future-tool-use", "future-agent-use")
    ]
    checkpoints = [
        s.plan_step_id
        for s in plan.steps
        if s.state != "removed" and (s.requires_human_confirmation or s.requires_human_review)
    ]
    warnings = [f.message for f in findings if f.result in ("valid-with-warnings", "invalid", "blocked")]

    return PlanSimulationReport(
        plan_id=plan.plan_id,
        ordered_step_ids=topo_order,
        unavailable_routes=unavailable_routes,
        missing_capabilities=missing_caps,
        blocked_step_ids=blocked_ids,
        human_checkpoint_step_ids=checkpoints,
        warnings=warnings,
        ready_for_approval=(overall in ("valid", "valid-with-warnings") and not blocked_ids),
    )
