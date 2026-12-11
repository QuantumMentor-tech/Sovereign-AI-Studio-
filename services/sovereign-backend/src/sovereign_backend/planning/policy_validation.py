"""
Plan policy validation (Step 45).
Blocks critical-risk plans, external-only steps without consent/gateway,
and ensures required human checkpoints exist.
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sovereign_backend.planning.models import (
    ExecutionPlanRecord,
    PlanValidationFinding,
)
from sovereign_backend.provider_security import ProviderSecurityService


def evaluate_plan_policies(
    plan: ExecutionPlanRecord,
    *,
    provider_security: ProviderSecurityService | None = None,
) -> list[PlanValidationFinding]:
    now = datetime.now(timezone.utc).isoformat()
    findings: list[PlanValidationFinding] = []

    if plan.risk_level == "critical":
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="risk",
                result="blocked",
                step_id=None,
                message="Critical-risk plans are blocked and cannot be approved.",
                created_at=now,
            )
        )

    for step in plan.steps:
        if step.state == "removed":
            continue
        if step.risk_level == "critical":
            findings.append(
                PlanValidationFinding(
                    validation_id=f"pval-{uuid.uuid4().hex}",
                    plan_id=plan.plan_id,
                    category="risk",
                    result="blocked",
                    step_id=step.plan_step_id,
                    message=f"Step '{step.title}' has critical risk and is blocked.",
                    created_at=now,
                )
            )
        if step.preferred_route_type == "external-provider":
            if provider_security is not None:
                gw = provider_security.state_controller.get_state()
                if gw.emergency_stopped or not gw.external_providers_enabled:
                    findings.append(
                        PlanValidationFinding(
                            validation_id=f"pval-{uuid.uuid4().hex}",
                            plan_id=plan.plan_id,
                            category="privacy",
                            result="blocked",
                            step_id=step.plan_step_id,
                            message=f"Step '{step.title}' prefers an external provider while external AI is disabled.",
                            created_at=now,
                        )
                    )
            if not (step.requires_human_confirmation or step.requires_human_review):
                findings.append(
                    PlanValidationFinding(
                        validation_id=f"pval-{uuid.uuid4().hex}",
                        plan_id=plan.plan_id,
                        category="human-approval",
                        result="valid-with-warnings",
                        step_id=step.plan_step_id,
                        message=f"External step '{step.title}' should have a human confirmation checkpoint.",
                        created_at=now,
                    )
                )

    if plan.human_checkpoint_count == 0 and len(plan.steps) >= 3:
        findings.append(
            PlanValidationFinding(
                validation_id=f"pval-{uuid.uuid4().hex}",
                plan_id=plan.plan_id,
                category="human-approval",
                result="valid-with-warnings",
                step_id=None,
                message="Multi-step plan has no human review checkpoint.",
                created_at=now,
            )
        )

    return findings
