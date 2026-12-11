"""
Comprehensive plan structure, dependency, limit, and policy validator (Step 45).
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sovereign_backend.planning.dependency_graph import validate_dependency_graph
from sovereign_backend.planning.models import (
    ExecutionPlanRecord,
    MAX_PLAN_STEPS,
    PlanValidationFinding,
    ValidationResultStatus,
)
from sovereign_backend.planning.policy_validation import evaluate_plan_policies
from sovereign_backend.provider_security import ProviderSecurityService


def validate_execution_plan(
    plan: ExecutionPlanRecord,
    *,
    provider_security: ProviderSecurityService | None = None,
) -> tuple[ValidationResultStatus, list[PlanValidationFinding], list[str]]:
    now = datetime.now(timezone.utc).isoformat()
    findings: list[PlanValidationFinding] = []
    active_steps = [s for s in plan.steps if s.state != "removed"]

    if not active_steps:
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="structure",
                result="invalid",
                step_id=None,
                message="Plan must contain at least one active step.",
                created_at=now,
            )
        )

    if len(active_steps) > MAX_PLAN_STEPS:
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="limits",
                result="invalid",
                step_id=None,
                message=f"Active step count ({len(active_steps)}) exceeds maximum ({MAX_PLAN_STEPS}).",
                created_at=now,
            )
        )

    dag_ok, dag_errors, topo_order = validate_dependency_graph(plan.steps, plan.dependencies)
    for err in dag_errors:
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="dependencies",
                result="invalid",
                step_id=None,
                message=err,
                created_at=now,
            )
        )

    policy_findings = evaluate_plan_policies(plan, provider_security=provider_security)
    findings.extend(policy_findings)

    if any(f.result == "blocked" for f in findings):
        overall: ValidationResultStatus = "blocked"
    elif any(f.result == "invalid" for f in findings) or not dag_ok:
        overall = "invalid"
    elif any(f.result == "valid-with-warnings" for f in findings):
        overall = "valid-with-warnings"
    else:
        overall = "valid"
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="structure",
                result="valid",
                step_id=None,
                message="Plan passed structure, dependency, and policy validation.",
                created_at=now,
            )
        )

    return overall, findings, topo_order
