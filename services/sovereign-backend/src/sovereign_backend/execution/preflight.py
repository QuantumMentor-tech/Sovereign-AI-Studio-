"""
Preflight validation for Step 49 execution runs.
Ensures plan is approved, selection decision is current, agent & skill are valid/enabled,
execution kind is supported, and authorization grant is active.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sovereign_backend.execution.authorization_consumption import verify_grant_for_step
from sovereign_backend.execution.dependency_scheduler import schedule_plan_steps
from sovereign_backend.execution.models import (
    SUPPORTED_EXECUTION_KINDS,
    UNSUPPORTED_EXECUTION_KINDS,
    ExecutionStartRequest,
    StepExecutionBinding,
)


class ExecutionPreflightError(ValueError):
    """Raised when preflight validation fails before execution can start."""


@dataclass
class ValidatedStepPlan:
    plan_step: Any
    binding: StepExecutionBinding
    selection_decision: Any
    agent_id: str
    agent_name: str
    skill_id: str
    skill_name: str
    target_kind: str
    target_id: str
    provider_id: str | None
    model_id: str | None


@dataclass
class PreflightResult:
    plan: Any
    ordered_steps: list[ValidatedStepPlan]


def run_preflight(
    request: ExecutionStartRequest,
    *,
    planning_repo: Any,
    selection_repo: Any,
    agent_registry: Any,
    auth_service: Any,
) -> PreflightResult:
    plan = planning_repo.get_plan(request.plan_id)
    if plan is None:
        raise ExecutionPreflightError(f"Execution plan '{request.plan_id}' was not found.")
    if getattr(plan, "state", "") != "approved":
        raise ExecutionPreflightError(
            f"Plan '{request.plan_id}' is not approved (state={getattr(plan, 'state', 'unknown')})."
        )

    plan_steps = getattr(plan, "steps", []) or []
    ordered_plan_steps = schedule_plan_steps(plan_steps)
    bindings_by_step = {b.plan_step_id: b for b in request.step_bindings}

    validated: list[ValidatedStepPlan] = []
    for p_step in ordered_plan_steps:
        binding = bindings_by_step.get(p_step.plan_step_id)
        if binding is None:
            raise ExecutionPreflightError(
                f"Missing execution binding for approved plan step '{p_step.plan_step_id}'."
            )
        if binding.execution_kind in UNSUPPORTED_EXECUTION_KINDS or binding.execution_kind not in SUPPORTED_EXECUTION_KINDS:
            raise ExecutionPreflightError(
                f"Execution kind '{binding.execution_kind}' is unsupported or blocked in Step 49."
            )

        decision = selection_repo.get_decision(binding.selection_decision_id)
        if decision is None:
            raise ExecutionPreflightError(
                f"Selection decision '{binding.selection_decision_id}' was not found."
            )
        if getattr(decision, "plan_step_id", None) != p_step.plan_step_id:
            raise ExecutionPreflightError(
                f"Selection decision '{binding.selection_decision_id}' does not match step '{p_step.plan_step_id}'."
            )

        agent_id = getattr(decision, "agent_id", "")
        skill_id = getattr(decision, "skill_id", "")
        agent = agent_registry.agents.get_agent(agent_id)
        if agent is None or not getattr(agent, "enabled", False):
            raise ExecutionPreflightError(
                f"Agent '{agent_id}' is missing or disabled."
            )
        skill = agent_registry.skills.get_skill(skill_id)
        if skill is None or not getattr(skill, "enabled", False):
            raise ExecutionPreflightError(
                f"Skill '{skill_id}' is missing or disabled."
            )

        verify_grant_for_step(
            auth_service,
            binding.authorization_grant_id,
            plan_step_id=p_step.plan_step_id,
            agent_id=agent_id,
            skill_id=skill_id,
        )

        primary_kind = getattr(decision, "primary_target_kind", None) or binding.execution_kind
        primary_id = getattr(decision, "primary_target_id", None) or "deterministic-local"
        validated.append(
            ValidatedStepPlan(
                plan_step=p_step,
                binding=binding,
                selection_decision=decision,
                agent_id=agent_id,
                agent_name=getattr(agent, "name", agent_id),
                skill_id=skill_id,
                skill_name=getattr(skill, "name", skill_id),
                target_kind=primary_kind,
                target_id=primary_id,
                provider_id=getattr(decision, "primary_provider_id", None),
                model_id=getattr(decision, "primary_model_id", None),
            )
        )

    return PreflightResult(plan=plan, ordered_steps=validated)
