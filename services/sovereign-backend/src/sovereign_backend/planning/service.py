"""
Planning & Task-Decomposition Service (Phase 8 Step 45).
Creates, validates, simulates, edits, revises, approves, rejects, and expires plans.
Never executes plans, invokes agents, invokes tools, or calls external providers.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
import uuid

from sovereign_backend.orchestration.repository import TaskRoutingRepository
from sovereign_backend.planning.dependency_graph import validate_dependency_graph
from sovereign_backend.planning.local_planner import propose_local_plan
from sovereign_backend.planning.models import (
    DEFAULT_PLAN_TTL_HOURS,
    ExecutionPlanRecord,
    MAX_PLAN_STEPS,
    PlanDependencyRecord,
    PlanSimulationReport,
    PlanStepRecord,
    PlanningStrategy,
    RiskLevel,
    StepKind,
    ValidationResultStatus,
)
from sovereign_backend.planning.normalization import normalize_plan_from_template
from sovereign_backend.planning.repository import PlanningRepository
from sovereign_backend.planning.simulation import simulate_execution_plan
from sovereign_backend.planning.template_registry import get_template_for_intent
from sovereign_backend.planning.validation import validate_execution_plan
from sovereign_backend.provider_security import ProviderSecurityService


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class PlanningService:
    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        provider_security: ProviderSecurityService | None = None,
        local_planner_fn: Callable[[str], dict[str, object] | None] | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = PlanningRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._routing_repo = TaskRoutingRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._provider_security = provider_security
        self._local_planner_fn = local_planner_fn

    def create_plan(
        self,
        *,
        task_request_id: str,
        strategy: PlanningStrategy = "deterministic-template",
    ) -> ExecutionPlanRecord:
        req = self._routing_repo.get_task_request(task_request_id)
        if req is None:
            raise LookupError(f"Task request '{task_request_id}' not found.")

        cls = self._routing_repo.get_latest_classification(task_request_id)
        if cls is None:
            raise ValueError("Task request must be classified before planning.")
        if cls.primary_intent == "unsupported":
            raise ValueError("Planning is blocked for unsupported task requests.")
        if cls.ambiguity_state == "clarification-required":
            raise ValueError("Planning is blocked until required clarification is resolved.")

        template_steps = get_template_for_intent(cls.primary_intent)
        used_strategy: PlanningStrategy = strategy
        if strategy == "local-model-assisted":
            proposed = propose_local_plan(
                request_text=req.request_text,
                has_secret_findings=(cls.sensitivity_category == "credential-like"),
                local_planner_fn=self._local_planner_fn,
            )
            if proposed is not None and isinstance(proposed.get("steps"), list):
                template_steps = proposed["steps"]  # type: ignore[assignment]
            else:
                used_strategy = "deterministic-template"

        plan = normalize_plan_from_template(
            task_request_id=task_request_id,
            routing_decision_id=None,
            title=f"Plan: {req.request_text[:80]}",
            summary=f"Decomposed {cls.primary_intent} plan ({cls.complexity_band}).",
            strategy=used_strategy,
            complexity=cls.complexity_band,
            template_steps=template_steps,
            preferred_route_type="local-model",
        )
        overall, findings, _ = validate_execution_plan(
            plan, provider_security=self._provider_security
        )
        plan.validations = findings
        plan.state = (
            "ready-for-review"
            if overall in ("valid", "valid-with-warnings")
            else "invalid"
        )
        return self._repo.save_plan(plan)

    def list_plans(self, task_request_id: str) -> list[ExecutionPlanRecord]:
        return self._repo.list_plans_for_task(task_request_id)

    def get_plan(self, plan_id: str) -> ExecutionPlanRecord | None:
        plan = self._repo.get_plan(plan_id)
        if plan is None:
            return None
        if plan.state in ("draft", "validating", "ready-for-review", "awaiting-approval"):
            if plan.expires_at <= _utc_now().isoformat():
                updated = self._repo.update_plan_state(plan_id=plan_id, new_state="expired")
                return updated or plan
        return plan

    def validate_plan(
        self, plan_id: str
    ) -> tuple[ExecutionPlanRecord, ValidationResultStatus]:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        overall, findings, _ = validate_execution_plan(
            plan, provider_security=self._provider_security
        )
        self._repo.replace_validations(plan_id, findings)
        if plan.state not in ("approved", "rejected", "expired", "superseded"):
            next_state = (
                "ready-for-review"
                if overall in ("valid", "valid-with-warnings")
                else "invalid"
            )
            self._repo.update_plan_state(plan_id=plan_id, new_state=next_state)
        refreshed = self._repo.get_plan(plan_id)
        assert refreshed is not None
        return refreshed, overall

    def simulate_plan(self, plan_id: str) -> PlanSimulationReport:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        return simulate_execution_plan(plan, provider_security=self._provider_security)

    def approve_plan(
        self, plan_id: str, *, expected_revision: int
    ) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "expired":
            raise ValueError("Plan has expired; create a revision before approving.")
        if plan.state == "approved":
            raise ValueError("Plan is already approved and immutable.")
        if plan.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the plan.")

        overall, findings, _ = validate_execution_plan(
            plan, provider_security=self._provider_security
        )
        self._repo.replace_validations(plan_id, findings)
        if overall in ("invalid", "blocked"):
            raise ValueError(f"Cannot approve plan with validation status '{overall}'.")

        updated = self._repo.update_plan_state(
            plan_id=plan_id,
            new_state="approved",
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Concurrent plan update prevented approval.")
        return updated

    def reject_plan(
        self, plan_id: str, *, expected_revision: int
    ) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable and cannot be rejected in place.")
        if plan.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the plan.")
        updated = self._repo.update_plan_state(
            plan_id=plan_id,
            new_state="rejected",
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Concurrent plan update prevented rejection.")
        return updated

    def revise_plan(self, plan_id: str) -> ExecutionPlanRecord:
        prior = self.get_plan(plan_id)
        if prior is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        self._repo.update_plan_state(plan_id=plan_id, new_state="superseded")

        now = _utc_now()
        now_iso = now.isoformat()
        expires_iso = (now + timedelta(hours=DEFAULT_PLAN_TTL_HOURS)).isoformat()
        new_plan_id = f"plan-{uuid.uuid4().hex}"
        old_to_new_step: dict[str, str] = {}
        active_steps = [s for s in prior.steps if s.state != "removed"]
        for s in active_steps:
            old_to_new_step[s.plan_step_id] = f"pstep-{uuid.uuid4().hex}"

        new_steps: list[PlanStepRecord] = []
        for s in active_steps:
            nsid = old_to_new_step[s.plan_step_id]
            new_steps.append(
                PlanStepRecord(
                    plan_step_id=nsid,
                    plan_id=new_plan_id,
                    sequence_hint=s.sequence_hint,
                    title=s.title,
                    description=s.description,
                    step_kind=s.step_kind,
                    required_capabilities=list(s.required_capabilities),
                    preferred_route_type=s.preferred_route_type,
                    preferred_target_id=s.preferred_target_id,
                    input_bindings=[],
                    expected_outputs=[],
                    dependencies=[
                        old_to_new_step[d] for d in s.dependencies if d in old_to_new_step
                    ],
                    risk_level=s.risk_level,
                    requires_human_confirmation=s.requires_human_confirmation,
                    requires_human_review=s.requires_human_review,
                    estimated_effort=s.estimated_effort,
                    state="proposed",
                    revision=1,
                    created_at=now_iso,
                    updated_at=now_iso,
                )
            )
        new_deps = [
            PlanDependencyRecord(
                dependency_id=f"pdep-{uuid.uuid4().hex}",
                plan_id=new_plan_id,
                predecessor_step_id=old_to_new_step[d.predecessor_step_id],
                successor_step_id=old_to_new_step[d.successor_step_id],
                created_at=now_iso,
            )
            for d in prior.dependencies
            if d.predecessor_step_id in old_to_new_step
            and d.successor_step_id in old_to_new_step
        ]

        new_plan = ExecutionPlanRecord(
            plan_id=new_plan_id,
            task_request_id=prior.task_request_id,
            routing_decision_id=prior.routing_decision_id,
            plan_version=prior.plan_version + 1,
            title=prior.title,
            summary=prior.summary,
            state="ready-for-review",
            planning_strategy=prior.planning_strategy,
            complexity=prior.complexity,
            risk_level=prior.risk_level,
            estimated_step_count=len(new_steps),
            human_checkpoint_count=prior.human_checkpoint_count,
            supersedes_plan_id=prior.plan_id,
            revision=1,
            created_at=now_iso,
            updated_at=now_iso,
            expires_at=expires_iso,
            steps=new_steps,
            dependencies=new_deps,
            validations=[],
        )
        return self._repo.save_plan(new_plan, change_summary=f"Revised from {prior.plan_id}")

    def add_step(
        self,
        *,
        plan_id: str,
        title: str,
        description: str,
        step_kind: StepKind,
        sequence_hint: int = 100,
        risk_level: RiskLevel = "low",
        requires_human_confirmation: bool = False,
        requires_human_review: bool = False,
    ) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable; create a revision to edit.")
        active_count = sum(1 for s in plan.steps if s.state != "removed")
        if active_count >= MAX_PLAN_STEPS:
            raise ValueError(f"Maximum active step count ({MAX_PLAN_STEPS}) reached.")

        now = _utc_now().isoformat()
        step = PlanStepRecord(
            plan_step_id=f"pstep-{uuid.uuid4().hex}",
            plan_id=plan_id,
            sequence_hint=sequence_hint,
            title=title.strip()[:160],
            description=description.strip()[:2000],
            step_kind=step_kind,
            required_capabilities=["natural-language-generation"],
            preferred_route_type="local-model",
            preferred_target_id=None,
            input_bindings=[],
            expected_outputs=[],
            dependencies=[],
            risk_level=risk_level,
            requires_human_confirmation=requires_human_confirmation,
            requires_human_review=requires_human_review,
            estimated_effort="medium",
            state="proposed",
            revision=1,
            created_at=now,
            updated_at=now,
        )
        self._repo.add_step(step)
        updated, _ = self.validate_plan(plan_id)
        return updated

    def update_step(
        self,
        *,
        plan_id: str,
        plan_step_id: str,
        title: str | None = None,
        description: str | None = None,
        sequence_hint: int | None = None,
        preferred_route_type: str | None = None,
        requires_human_confirmation: bool | None = None,
        requires_human_review: bool | None = None,
    ) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable; create a revision to edit.")
        ok = self._repo.update_step(
            plan_id=plan_id,
            plan_step_id=plan_step_id,
            title=title,
            description=description,
            sequence_hint=sequence_hint,
            preferred_route_type=preferred_route_type,
            requires_human_confirmation=requires_human_confirmation,
            requires_human_review=requires_human_review,
        )
        if not ok:
            raise LookupError(f"Plan step '{plan_step_id}' not found.")
        updated, _ = self.validate_plan(plan_id)
        return updated

    def remove_step(self, *, plan_id: str, plan_step_id: str) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable; create a revision to edit.")
        if not self._repo.remove_step(plan_id=plan_id, plan_step_id=plan_step_id):
            raise LookupError(f"Plan step '{plan_step_id}' not found.")
        updated, _ = self.validate_plan(plan_id)
        return updated

    def add_dependency(
        self,
        *,
        plan_id: str,
        predecessor_step_id: str,
        successor_step_id: str,
    ) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable; create a revision to edit.")

        candidate_dep = PlanDependencyRecord(
            dependency_id=f"pdep-{uuid.uuid4().hex}",
            plan_id=plan_id,
            predecessor_step_id=predecessor_step_id,
            successor_step_id=successor_step_id,
            created_at=_utc_now().isoformat(),
        )
        dag_ok, errors, _ = validate_dependency_graph(
            plan.steps, [*plan.dependencies, candidate_dep]
        )
        if not dag_ok:
            raise ValueError("; ".join(errors))

        self._repo.add_dependency(candidate_dep)
        updated, _ = self.validate_plan(plan_id)
        return updated

    def remove_dependency(self, *, plan_id: str, dependency_id: str) -> ExecutionPlanRecord:
        plan = self.get_plan(plan_id)
        if plan is None:
            raise LookupError(f"Plan '{plan_id}' not found.")
        if plan.state == "approved":
            raise ValueError("Approved plans are immutable; create a revision to edit.")
        if not self._repo.remove_dependency(plan_id=plan_id, dependency_id=dependency_id):
            raise LookupError(f"Dependency '{dependency_id}' not found.")
        updated, _ = self.validate_plan(plan_id)
        return updated
