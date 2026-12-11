"""
Plan normalization (Step 45).
Assigns UUIDs, normalizes sequence hints, inputs/outputs, dependencies,
and computes coarse risk & checkpoint counts.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from sovereign_backend.planning.models import (
    DEFAULT_PLAN_TTL_HOURS,
    ExecutionPlanRecord,
    MAX_PLAN_SUMMARY_LENGTH,
    MAX_PLAN_TITLE_LENGTH,
    PlanDependencyRecord,
    PlanStepRecord,
    PlanningStrategy,
    RiskLevel,
    StepExpectedOutput,
    StepInputBinding,
)


def normalize_plan_from_template(
    *,
    task_request_id: str,
    routing_decision_id: str | None,
    title: str,
    summary: str,
    strategy: PlanningStrategy,
    complexity: str,
    template_steps: list[dict[str, object]],
    preferred_route_type: str | None = None,
    preferred_target_id: str | None = None,
    supersedes_plan_id: str | None = None,
    plan_version: int = 1,
) -> ExecutionPlanRecord:
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    expires_iso = (now + timedelta(hours=DEFAULT_PLAN_TTL_HOURS)).isoformat()
    plan_id = f"plan-{uuid.uuid4().hex}"

    key_to_step_id: dict[str, str] = {}
    for idx, raw in enumerate(template_steps):
        key = str(raw.get("key") or f"step_{idx + 1}")
        key_to_step_id[key] = f"pstep-{uuid.uuid4().hex}"

    steps: list[PlanStepRecord] = []
    deps: list[PlanDependencyRecord] = []

    for idx, raw in enumerate(template_steps):
        key = str(raw.get("key") or f"step_{idx + 1}")
        step_id = key_to_step_id[key]
        dep_keys = [str(k) for k in (raw.get("depends_on") or [])]  # type: ignore[union-attr]
        dep_ids = [key_to_step_id[k] for k in dep_keys if k in key_to_step_id]

        for pred_id in dep_ids:
            deps.append(
                PlanDependencyRecord(
                    dependency_id=f"pdep-{uuid.uuid4().hex}",
                    plan_id=plan_id,
                    predecessor_step_id=pred_id,
                    successor_step_id=step_id,
                    created_at=now_iso,
                )
            )

        inputs = [
            StepInputBinding(
                plan_step_input_id=f"pinp-{uuid.uuid4().hex}",
                plan_step_id=step_id,
                input_key="task_request",
                input_kind="task-request",
                source_reference=task_request_id,
                required=True,
                description="Normalized task request",
            )
        ]
        for pred_id in dep_ids:
            inputs.append(
                StepInputBinding(
                    plan_step_input_id=f"pinp-{uuid.uuid4().hex}",
                    plan_step_id=step_id,
                    input_key=f"from_{pred_id[:10]}",
                    input_kind="prior-step-output",
                    source_reference=pred_id,
                    required=True,
                    description="Output from predecessor step",
                )
            )

        out_key = str(raw.get("output_key") or f"out_{idx + 1}")
        out_kind = str(raw.get("output_kind") or "text")
        outputs = [
            StepExpectedOutput(
                plan_step_output_id=f"pout-{uuid.uuid4().hex}",
                plan_step_id=step_id,
                output_key=out_key,
                output_kind=out_kind,  # type: ignore[arg-type]
                required=True,
                description=f"Expected output ({out_kind})",
                maximum_size_hint="medium",
            )
        ]

        steps.append(
            PlanStepRecord(
                plan_step_id=step_id,
                plan_id=plan_id,
                sequence_hint=(idx + 1) * 10,
                title=str(raw.get("title", f"Step {idx + 1}"))[:MAX_PLAN_TITLE_LENGTH],
                description=str(raw.get("description", ""))[:2000],
                step_kind=str(raw.get("step_kind", "analysis")),  # type: ignore[arg-type]
                required_capabilities=[str(c) for c in (raw.get("capabilities") or [])],  # type: ignore[union-attr]
                preferred_route_type=preferred_route_type,
                preferred_target_id=preferred_target_id,
                input_bindings=inputs,
                expected_outputs=outputs,
                dependencies=dep_ids,
                risk_level=str(raw.get("risk_level", "low")),  # type: ignore[arg-type]
                requires_human_confirmation=bool(raw.get("requires_human_confirmation", False)),
                requires_human_review=bool(raw.get("requires_human_review", False)),
                estimated_effort=str(raw.get("effort", "medium")),  # type: ignore[arg-type]
                state="proposed",
                revision=1,
                created_at=now_iso,
                updated_at=now_iso,
            )
        )

    risk_order = {"low": 1, "moderate": 2, "high": 3, "critical": 4, "unknown": 2}
    overall_risk: RiskLevel = max(
        (s.risk_level for s in steps),
        key=lambda r: risk_order.get(r, 0),
        default="low",
    )
    checkpoint_count = sum(
        1 for s in steps if s.requires_human_confirmation or s.requires_human_review
    )

    return ExecutionPlanRecord(
        plan_id=plan_id,
        task_request_id=task_request_id,
        routing_decision_id=routing_decision_id,
        plan_version=plan_version,
        title=title[:MAX_PLAN_TITLE_LENGTH],
        summary=summary[:MAX_PLAN_SUMMARY_LENGTH],
        state="draft",
        planning_strategy=strategy,
        complexity=complexity,
        risk_level=overall_risk,
        estimated_step_count=len(steps),
        human_checkpoint_count=checkpoint_count,
        supersedes_plan_id=supersedes_plan_id,
        revision=1,
        created_at=now_iso,
        updated_at=now_iso,
        expires_at=expires_iso,
        steps=steps,
        dependencies=deps,
        validations=[],
    )
