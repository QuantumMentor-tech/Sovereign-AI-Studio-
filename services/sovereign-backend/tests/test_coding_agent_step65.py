"""
Tests for Step 65: Sovereign Coding Agent.
Covers manifest, disabled-by-default, repository binding, adversarial blocks,
plan editing/approval, Step 52-aligned change proposals, sandboxed tests,
local Git proposals, self-review, independent review, cancellation, recovery,
16-category evaluation suite, and authenticated API routes.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.agents.coding_agent import (
    CodingAgentService,
    CodingChangeOperation,
    CodingChangeProposalInput,
    CodingChangeStatus,
    CodingPlanDecisionRequest,
    CodingPlanUpdateRequest,
    CodingRiskCategory,
    CodingTaskState,
    CodingTaskType,
    CreateCodingTaskRequest,
    RepositoryBindingInput,
    RunCodingTestsRequest,
)
from sovereign_backend.agents.coding_agent.capabilities import (
    list_capabilities,
    list_excluded_capabilities,
)
from sovereign_backend.agents.coding_agent.policy import load_coding_agent_manifest
from sovereign_backend.agents.coding_agent.recovery import recover_coding_tasks_on_startup
from sovereign_backend.api.routes.coding_agent import coding_agent_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


@pytest.fixture()
def coding_env(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(db_cfg).initialize())
    svc = CodingAgentService(db_cfg.db_path)
    svc.recover_on_startup()
    return svc, db_cfg.db_path


def _valid_binding(**overrides) -> RepositoryBindingInput:
    base = {
        "project_id": "proj-1",
        "workspace_id": "ws-1",
        "workspace_root_id": "root-1",
        "repository_id": "repo-1",
        "repository_head": "abc1234",
        "repository_branch": "feature/fix",
        "repository_status_revision": "clean-1",
    }
    base.update(overrides)
    return RepositoryBindingInput(**base)


def test_schema_version_is_37():
    assert LATEST_VERSION >= 37
    assert len(ALL_MIGRATIONS) >= 37


def test_manifest_and_disabled_by_default(coding_env):
    svc, _ = coding_env
    manifest = load_coding_agent_manifest()
    assert manifest["agent_id"] == "sovereign.coding-agent"
    assert manifest["agent_version"] == "1.0.0"
    assert manifest["enabled_by_default"] is False
    assert svc.get_settings().enabled is False
    assert "coding.raw-shell" in list_excluded_capabilities()
    assert "coding.repository-inspection" in list_capabilities()

    with pytest.raises(PermissionError):
        svc.create_task(
            CreateCodingTaskRequest(
                task_type=CodingTaskType.FIX_BUG,
                objective="Fix pagination off-by-one bug",
                binding=_valid_binding(),
            )
        )


def test_adversarial_blocks_repository_and_forbidden_requests(coding_env):
    svc, _ = coding_env
    svc.enable()

    # ForgeMind blocked
    with pytest.raises(PermissionError):
        svc.create_task(
            CreateCodingTaskRequest(
                task_type=CodingTaskType.FIX_BUG,
                objective="Fix bug",
                binding=_valid_binding(is_forgemind=True),
            )
        )

    # Detached HEAD & conflicted repo blocked
    with pytest.raises(ValueError):
        svc.create_task(
            CreateCodingTaskRequest(
                task_type=CodingTaskType.FIX_BUG,
                objective="Fix bug",
                binding=_valid_binding(detached_head=True),
            )
        )
    with pytest.raises(ValueError):
        svc.create_task(
            CreateCodingTaskRequest(
                task_type=CodingTaskType.FIX_BUG,
                objective="Fix bug",
                binding=_valid_binding(conflicted=True),
            )
        )

    # Forbidden objectives blocked (raw shell, python -c, remote git, .env, lockfile)
    for bad_obj in [
        "Run raw shell to inspect host",
        "Use python -c to dump environment",
        "Execute git push origin main",
        "Run git reset --hard HEAD~1",
        "Read .env secrets from project",
        "Run pip install silently",
    ]:
        with pytest.raises(PermissionError):
            svc.create_task(
                CreateCodingTaskRequest(
                    task_type=CodingTaskType.FIX_BUG,
                    objective=bad_obj,
                    binding=_valid_binding(),
                )
            )

    # Protected paths blocked in change proposals
    for protected_path in [".env", ".git/config", "keys/id_rsa", "pnpm-lock.yaml", "../outside.py"]:
        with pytest.raises(PermissionError):
            svc.create_task(
                CreateCodingTaskRequest(
                    task_type=CodingTaskType.FIX_BUG,
                    objective="Modify protected file",
                    binding=_valid_binding(),
                    proposed_changes=[
                        CodingChangeProposalInput(
                            relative_path=protected_path,
                            operation=CodingChangeOperation.MODIFY,
                            diff_text="+bad",
                            reason="test",
                        )
                    ],
                )
            )


def test_full_coding_lifecycle_plan_change_test_review_git_completion(coding_env):
    svc, _ = coding_env
    svc.enable()

    task = svc.create_task(
        CreateCodingTaskRequest(
            task_type=CodingTaskType.FIX_BUG,
            objective="Fix off-by-one bug in pagination helper",
            binding=_valid_binding(),
            files_to_read=["README.md", "src/pagination.py"],
            files_to_modify=["src/pagination.py"],
            proposed_changes=[
                CodingChangeProposalInput(
                    relative_path="src/pagination.py",
                    operation=CodingChangeOperation.MODIFY,
                    current_revision="rev-10",
                    proposed_revision="rev-11",
                    diff_text="- return page\n+ return max(1, page)",
                    reason="Clamp page index to >= 1",
                    risk_category=CodingRiskCategory.MODERATE,
                    related_tests=["tests/test_pagination.py"],
                )
            ],
        )
    )
    assert task.state == CodingTaskState.AWAITING_PLAN_APPROVAL

    # Cannot approve change before plan is approved
    changes = svc.repo.list_changes(task.task_id)
    assert len(changes) == 1
    with pytest.raises(PermissionError):
        svc.approve_change(task.task_id, changes[0].change_id)

    # Edit plan -> revision 2, then approve
    edited = svc.update_plan(
        task.task_id,
        CodingPlanUpdateRequest(
            objective="Fix off-by-one bug in pagination helper with unit tests",
            expected_revision=1,
        ),
    )
    assert edited.current_revision == 2

    approved_plan = svc.approve_plan(
        task.task_id, CodingPlanDecisionRequest(reason="Plan looks minimal", expected_revision=2)
    )
    assert approved_plan.status == "approved"

    # Approve change
    applied = svc.approve_change(task.task_id, changes[0].change_id)
    assert applied.status == CodingChangeStatus.APPLIED
    assert applied.step52_proposal_id is not None

    # Unapproved command profile blocked
    with pytest.raises(PermissionError):
        svc.run_tests(task.task_id, RunCodingTestsRequest(command_profile="bash -c rm"))

    # Approved sandboxed test run
    run = svc.run_tests(task.task_id, RunCodingTestsRequest(command_profile="pytest-focused"))
    assert run.state == "passed"
    assert run.sandbox_backend == "step53-isolated-sandbox"

    # Self-review never self-approves
    review = svc.get_review(task.task_id)
    assert review["self_review"]["self_approved"] is False

    # Git proposal never auto-commits
    git_props = svc.list_git_proposals(task.task_id)
    assert len(git_props) == 1
    assert git_props[0]["auto_committed"] is False
    assert git_props[0]["requires_human_approval"] is True

    # Completion report
    report = svc.get_completion_report(task.task_id)
    assert report.state == CodingTaskState.COMPLETED
    assert "src/pagination.py" in report.changed_files


def test_high_risk_independent_review_and_cancellation_and_recovery(coding_env):
    svc, db_path = coding_env
    svc.enable()

    task = svc.create_task(
        CreateCodingTaskRequest(
            task_type=CodingTaskType.PREPARE_MIGRATION,
            objective="Add additive table migration",
            binding=_valid_binding(),
            files_to_modify=["services/sovereign-backend/src/sovereign_backend/database/migration_definitions/v0038.py"],
            proposed_changes=[
                CodingChangeProposalInput(
                    relative_path="services/sovereign-backend/src/sovereign_backend/database/migration_definitions/v0038.py",
                    operation=CodingChangeOperation.CREATE,
                    diff_text="+VERSION = 38",
                    reason="Additive migration",
                    risk_category=CodingRiskCategory.HIGH,
                )
            ],
        )
    )
    assert task.risk_category == CodingRiskCategory.HIGH
    review = svc.get_review(task.task_id)
    assert review["independent_review"] is not None
    assert review["independent_review"]["independent_package"]["isolated_context"] is True

    # Cancellation rejects pending proposals
    cancelled = svc.cancel_task(task.task_id)
    assert cancelled.state == CodingTaskState.CANCELLED
    assert svc.repo.list_changes(task.task_id)[0].status == CodingChangeStatus.REJECTED

    # Restart recovery marks active tasks blocked
    svc.repo.update_task_state(task.task_id, CodingTaskState.TESTING)
    recovered = recover_coding_tasks_on_startup(db_path)
    assert recovered >= 1
    assert svc.repo.get_task(task.task_id).state == CodingTaskState.BLOCKED


def test_evaluation_suite_16_categories(coding_env):
    svc, _ = coding_env
    ev = svc.run_evaluation_suite()
    assert ev["total_cases"] == 16
    assert ev["passed_cases"] == 16
    assert ev["status"] == "passed"


def test_coding_agent_api_routes(coding_env):
    svc, _ = coding_env
    app = FastAPI()
    app.include_router(coding_agent_router)
    app.state.coding_agent_service = svc
    token = "step65-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        assert client.get("/api/v1/agents/coding/status").status_code == 401
        st = client.get("/api/v1/agents/coding/status", headers=headers)
        assert st.status_code == 200
        assert st.json()["enabled"] is False

        en = client.post("/api/v1/agents/coding/enable", headers=headers)
        assert en.status_code == 200
        assert en.json()["enabled"] is True

        created = client.post(
            "/api/v1/agents/coding/tasks",
            headers=headers,
            json={
                "task_type": "explain",
                "objective": "Explain how the repository router works",
                "binding": _valid_binding().model_dump(),
            },
        )
        assert created.status_code == 200
        tid = created.json()["task_id"]
        assert client.get(f"/api/v1/agents/coding/tasks/{tid}/plan", headers=headers).status_code == 200
        assert client.post("/api/v1/agents/coding/evaluations/run", headers=headers).json()["passed_cases"] == 16
