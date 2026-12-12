"""
Step 49: Execution, Retry, Recovery, and Rollback — unit, integration, and chaos tests.
"""
from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass, field
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.execution import (
    MAX_OUTPUT_BYTES,
    ExecutionCoordinator,
    ExecutionRepository,
    ExecutionStartRequest,
    ExternalProviderExecutor,
    LocalModelExecutor,
    StepExecutionBinding,
)
from sovereign_backend.execution.authorization_consumption import AuthorizationConsumptionError
from sovereign_backend.execution.dependency_scheduler import DependencyScheduleError, schedule_plan_steps
from sovereign_backend.execution.output_validation import OutputValidationError, validate_step_output
from sovereign_backend.execution.preflight import ExecutionPreflightError


# ── Lightweight test doubles for Step 45/46/47/48 boundaries ─────────────────


@dataclass
class _StubPlanStep:
    plan_step_id: str
    title: str
    description: str = "Execute approved step"
    depends_on: list[str] = field(default_factory=list)
    sequence_hint: int = 0


@dataclass
class _StubPlan:
    plan_id: str
    revision: int = 1
    state: str = "approved"
    steps: list[_StubPlanStep] = field(default_factory=list)


class _StubPlanningRepo:
    def __init__(self) -> None:
        self.plans: dict[str, _StubPlan] = {}

    def get_plan(self, plan_id: str) -> _StubPlan | None:
        return self.plans.get(plan_id)


@dataclass
class _StubFallbackEntry:
    target_kind: str
    target_id: str
    provider_id: str | None = None
    model_id: str | None = None


@dataclass
class _StubSelectionDecision:
    selection_decision_id: str
    plan_step_id: str
    agent_id: str
    skill_id: str
    primary_target_kind: str = "deterministic"
    primary_target_id: str = "deterministic-local"
    primary_provider_id: str | None = None
    primary_model_id: str | None = None
    fallback_route: list[_StubFallbackEntry] = field(default_factory=list)
    candidates: list[Any] = field(default_factory=list)


class _StubSelectionRepo:
    def __init__(self) -> None:
        self.decisions: dict[str, _StubSelectionDecision] = {}

    def get_decision(self, decision_id: str) -> _StubSelectionDecision | None:
        return self.decisions.get(decision_id)


@dataclass
class _StubAgent:
    agent_id: str
    name: str
    enabled: bool = True


@dataclass
class _StubSkill:
    skill_id: str
    name: str
    enabled: bool = True


class _StubAgentStore:
    def __init__(self) -> None:
        self.items: dict[str, _StubAgent] = {
            "agent-local": _StubAgent("agent-local", "Local Specialist", enabled=True)
        }

    def get_agent(self, agent_id: str) -> _StubAgent | None:
        return self.items.get(agent_id)


class _StubSkillStore:
    def __init__(self) -> None:
        self.items: dict[str, _StubSkill] = {
            "skill-summarize": _StubSkill("skill-summarize", "Summarize", enabled=True)
        }

    def get_skill(self, skill_id: str) -> _StubSkill | None:
        return self.items.get(skill_id)


class _StubAgentRegistry:
    def __init__(self) -> None:
        self.agents = _StubAgentStore()
        self.skills = _StubSkillStore()


@dataclass
class _StubGrantSubject:
    plan_step_id: str
    agent_id: str
    skill_id: str


@dataclass
class _StubGrant:
    authorization_grant_id: str
    subject: _StubGrantSubject
    status: str = "active"
    granted_permissions: list[str] = field(default_factory=list)


class _StubAuthService:
    def __init__(self) -> None:
        self.grants: dict[str, _StubGrant] = {}

    def issue(
        self,
        plan_step_id: str,
        *,
        agent_id: str = "agent-local",
        skill_id: str = "skill-summarize",
        granted_permissions: list[str] | None = None,
    ) -> str:
        gid = f"grant_{uuid.uuid4().hex[:8]}"
        self.grants[gid] = _StubGrant(
            authorization_grant_id=gid,
            subject=_StubGrantSubject(plan_step_id=plan_step_id, agent_id=agent_id, skill_id=skill_id),
            status="active",
            granted_permissions=granted_permissions or [],
        )
        return gid

    def get_grant(self, authorization_grant_id: str) -> _StubGrant | None:
        return self.grants.get(authorization_grant_id)

    def consume_grant(
        self,
        authorization_grant_id: str,
        *,
        plan_step_id: str,
        agent_id: str,
        skill_id: str,
    ) -> _StubGrant:
        g = self.grants.get(authorization_grant_id)
        if g is None:
            raise LookupError("Grant not found.")
        if g.status != "active":
            raise ValueError(f"Grant not active (status={g.status}).")
        if g.subject.plan_step_id != plan_step_id or g.subject.agent_id != agent_id or g.subject.skill_id != skill_id:
            raise ValueError("Grant subject mismatch.")
        g.status = "consumed"
        return g


@pytest.fixture
def exec_env(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    repo = ExecutionRepository(cfg.db_path)
    planning_repo = _StubPlanningRepo()
    selection_repo = _StubSelectionRepo()
    agent_registry = _StubAgentRegistry()
    auth_service = _StubAuthService()
    return cfg, repo, planning_repo, selection_repo, agent_registry, auth_service


def test_migration_v21_tables_exist(exec_env):
    cfg, *_ = exec_env
    assert LATEST_VERSION == 21
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'sovereign_execution_%'"
        ).fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_execution_runs",
        "sovereign_execution_run_steps",
        "sovereign_execution_attempts",
        "sovereign_execution_step_outputs",
        "sovereign_execution_human_checkpoints",
        "sovereign_execution_recovery_checkpoints",
        "sovereign_execution_retry_decisions",
        "sovereign_execution_fallback_transitions",
        "sovereign_execution_rollbacks",
        "sovereign_execution_rollback_actions",
    }
    assert expected.issubset(names)


def test_deterministic_execution_and_single_use_grant_consumption(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_1"] = _StubPlan(
        plan_id="plan_1",
        steps=[
            _StubPlanStep("step_1", "First step", sequence_hint=1),
            _StubPlanStep("step_2", "Second step", depends_on=["step_1"], sequence_hint=2),
        ],
    )
    selection_repo.decisions["sel_1"] = _StubSelectionDecision("sel_1", "step_1", "agent-local", "skill-summarize")
    selection_repo.decisions["sel_2"] = _StubSelectionDecision("sel_2", "step_2", "agent-local", "skill-summarize")
    g1 = auth_service.issue("step_1")
    g2 = auth_service.issue("step_2")

    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
    )
    req = ExecutionStartRequest(
        plan_id="plan_1",
        step_bindings=[
            StepExecutionBinding("step_1", "sel_1", g1, "deterministic"),
            StepExecutionBinding("step_2", "sel_2", g2, "deterministic"),
        ],
    )
    run = asyncio.run(coord.start_execution(req))
    assert run.state == "completed"
    assert run.completed_steps == 2
    assert auth_service.get_grant(g1).status == "consumed"
    assert auth_service.get_grant(g2).status == "consumed"

    outputs = repo.list_outputs(run.execution_run_id)
    assert len(outputs) == 2
    assert all(o.is_active and not o.rolled_back for o in outputs)

    # Reusing the same consumed grant must fail
    with pytest.raises(AuthorizationConsumptionError):
        asyncio.run(coord.start_execution(req))


def test_unsupported_execution_kinds_blocked_in_preflight(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_bad"] = _StubPlan(
        plan_id="plan_bad",
        steps=[_StubPlanStep("step_1", "Bad step")],
    )
    selection_repo.decisions["sel_1"] = _StubSelectionDecision("sel_1", "step_1", "agent-local", "skill-summarize")
    g1 = auth_service.issue("step_1")
    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
    )
    for bad_kind in ("shell", "file-write", "web-research", "agent-delegation", "parallel-agent"):
        with pytest.raises(ExecutionPreflightError):
            asyncio.run(
                coord.start_execution(
                    ExecutionStartRequest(
                        plan_id="plan_bad",
                        step_bindings=[StepExecutionBinding("step_1", "sel_1", g1, bad_kind)],
                    )
                )
            )


def test_chaos_bounded_retry_then_succeed(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_retry"] = _StubPlan(
        plan_id="plan_retry",
        steps=[_StubPlanStep("step_1", "Retry step")],
    )
    selection_repo.decisions["sel_1"] = _StubSelectionDecision(
        "sel_1",
        "step_1",
        "agent-local",
        "skill-summarize",
        primary_target_kind="local-model",
        primary_target_id="local-q4",
    )
    g1 = auth_service.issue("step_1")

    calls = {"n": 0}

    async def flaky_local(**_kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("transient runtime hiccup")
        return "Recovered local response"

    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
        local_executor=LocalModelExecutor(runner=flaky_local),
    )
    run = asyncio.run(
        coord.start_execution(
            ExecutionStartRequest(
                plan_id="plan_retry",
                step_bindings=[StepExecutionBinding("step_1", "sel_1", g1, "local-model")],
            )
        )
    )
    assert run.state == "completed"
    assert run.total_retries == 1
    attempts = repo.list_attempts(run.execution_run_id)
    assert len(attempts) == 2
    assert attempts[0].status == "failed"
    assert attempts[1].status == "succeeded"


def test_chaos_exhausted_retries_trigger_approved_fallback(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_fb"] = _StubPlan(
        plan_id="plan_fb",
        steps=[_StubPlanStep("step_1", "Fallback step")],
    )
    selection_repo.decisions["sel_1"] = _StubSelectionDecision(
        "sel_1",
        "step_1",
        "agent-local",
        "skill-summarize",
        primary_target_kind="local-model",
        primary_target_id="local-q4",
        fallback_route=[
            _StubFallbackEntry("external-provider", "ext-unapproved"),  # must be skipped without permission
            _StubFallbackEntry("deterministic", "deterministic-fallback"),
        ],
    )
    g1 = auth_service.issue("step_1", granted_permissions=["local-model"])

    async def always_fail_local(**_kwargs):
        raise RuntimeError("persistent local failure")

    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
        local_executor=LocalModelExecutor(runner=always_fail_local),
    )
    run = asyncio.run(
        coord.start_execution(
            ExecutionStartRequest(
                plan_id="plan_fb",
                step_bindings=[StepExecutionBinding("step_1", "sel_1", g1, "local-model")],
            )
        )
    )
    assert run.state == "completed"
    steps = repo.list_steps(run.execution_run_id)
    assert steps[0].fallback_count == 1
    assert steps[0].current_target_kind == "deterministic"


def test_human_checkpoint_pause_and_approve_resumes_to_completion(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_hc"] = _StubPlan(
        plan_id="plan_hc",
        steps=[
            _StubPlanStep("step_1", "Prepare", sequence_hint=1),
            _StubPlanStep("step_2", "Human gate", depends_on=["step_1"], sequence_hint=2),
            _StubPlanStep("step_3", "Finalize", depends_on=["step_2"], sequence_hint=3),
        ],
    )
    for sid in ("step_1", "step_2", "step_3"):
        selection_repo.decisions[f"sel_{sid}"] = _StubSelectionDecision(
            f"sel_{sid}", sid, "agent-local", "skill-summarize"
        )
    g1 = auth_service.issue("step_1")
    g2 = auth_service.issue("step_2")
    g3 = auth_service.issue("step_3")

    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
    )
    run = asyncio.run(
        coord.start_execution(
            ExecutionStartRequest(
                plan_id="plan_hc",
                step_bindings=[
                    StepExecutionBinding("step_1", "sel_step_1", g1, "deterministic"),
                    StepExecutionBinding("step_2", "sel_step_2", g2, "human-checkpoint"),
                    StepExecutionBinding("step_3", "sel_step_3", g3, "deterministic"),
                ],
            )
        )
    )
    assert run.state == "paused-for-human"
    cps = repo.list_human_checkpoints(run.execution_run_id)
    assert len(cps) == 1
    assert cps[0].status == "pending"

    resumed = asyncio.run(coord.approve_checkpoint(cps[0].checkpoint_id, note="Looks good"))
    assert resumed.state == "completed"
    assert resumed.completed_steps == 3


def test_startup_orphan_recovery_and_logical_rollback(exec_env):
    _, repo, planning_repo, selection_repo, agent_registry, auth_service = exec_env
    planning_repo.plans["plan_rec"] = _StubPlan(
        plan_id="plan_rec",
        steps=[
            _StubPlanStep("step_1", "External step", sequence_hint=1),
            _StubPlanStep("step_2", "Second step", depends_on=["step_1"], sequence_hint=2),
        ],
    )
    selection_repo.decisions["sel_1"] = _StubSelectionDecision(
        "sel_1", "step_1", "agent-local", "skill-summarize", primary_target_kind="external-provider", primary_target_id="ext-1"
    )
    selection_repo.decisions["sel_2"] = _StubSelectionDecision(
        "sel_2", "step_2", "agent-local", "skill-summarize"
    )
    g1 = auth_service.issue("step_1")
    g2 = auth_service.issue("step_2")

    coord = ExecutionCoordinator(
        repo=repo,
        planning_repo=planning_repo,
        selection_repo=selection_repo,
        agent_registry=agent_registry,
        auth_service=auth_service,
        external_executor=ExternalProviderExecutor(runner=lambda **_kw: _async_val("External ok")),
    )
    # Dry run creates queued run, simulate mid-flight running external step
    run = asyncio.run(
        coord.start_execution(
            ExecutionStartRequest(
                plan_id="plan_rec",
                step_bindings=[
                    StepExecutionBinding("step_1", "sel_1", g1, "external-provider"),
                    StepExecutionBinding("step_2", "sel_2", g2, "deterministic"),
                ],
                dry_run=True,
            )
        )
    )
    steps = repo.list_steps(run.execution_run_id)
    run.state = "running"
    run.current_step_id = steps[0].execution_step_id
    repo.update_run(run)

    interrupted_count = coord.recover_orphaned_runs_on_startup()
    assert interrupted_count == 1
    interrupted_run = repo.get_run(run.execution_run_id)
    assert interrupted_run is not None
    assert interrupted_run.state == "interrupted"
    assert interrupted_run.outcome_unknown_warning is True

    opts = coord.get_recovery_options(run.execution_run_id)
    assert opts["can_resume"] is True
    assert opts["outcome_unknown_warning"] is True

    resumed = asyncio.run(coord.resume_execution(run.execution_run_id))
    assert resumed.state == "completed"

    rb = coord.rollback_execution(run.execution_run_id, scope="from-step", target_step_id="step_2", reason="revert step 2")
    assert rb.superseded_output_count == 1
    outputs = repo.list_outputs(run.execution_run_id)
    assert outputs[0].is_active is True
    assert outputs[1].is_active is False
    assert outputs[1].rolled_back is True


async def _async_val(val: str) -> str:
    return val


def test_output_validation_bounds_and_redaction():
    with pytest.raises(OutputValidationError):
        validate_step_output("   ")
    with pytest.raises(OutputValidationError):
        validate_step_output("x" * (MAX_OUTPUT_BYTES + 1))

    sanitized, byte_size, digest = validate_step_output("Token sk-1234567890abcdefghij leaked")
    assert "sk-1234567890abcdefghij" not in sanitized
    assert "[REDACTED_CREDENTIAL]" in sanitized
    assert byte_size == len(sanitized.encode("utf-8"))
    assert len(digest) == 64


def test_dependency_cycle_detection():
    s1 = _StubPlanStep("a", "A", depends_on=["b"])
    s2 = _StubPlanStep("b", "B", depends_on=["a"])
    with pytest.raises(DependencyScheduleError):
        schedule_plan_steps([s1, s2])
