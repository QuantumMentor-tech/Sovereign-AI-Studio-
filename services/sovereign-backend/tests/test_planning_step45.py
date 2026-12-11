"""
Comprehensive tests & 120-item evaluation fixture suite for Phase 8 Step 45:
Planning and Task-Decomposition Engine.
"""
from __future__ import annotations

from pathlib import Path
import sqlite3

from fastapi.testclient import TestClient
from pydantic import SecretStr
import pytest

from sovereign_backend.app import create_app
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.orchestration import TaskRoutingService
from sovereign_backend.planning import PlanningService
from sovereign_backend.planning.dependency_graph import validate_dependency_graph
from sovereign_backend.planning.models import MAX_PLAN_STEPS, PlanDependencyRecord, PlanStepRecord


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


@pytest.mark.asyncio
async def test_plan_creation_simulation_revision_and_immutability(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)

    req = routing.create_task_request(
        request_text="Implement a function to merge two sorted lists and write unit tests.",
        project_id="proj-1",
        requested_output_kind="code",
    )
    routing.classify_task_request(req.task_request_id)

    plan = planning.create_plan(task_request_id=req.task_request_id)
    assert plan.state == "ready-for-review"
    assert len(plan.steps) == 6
    assert plan.human_checkpoint_count >= 1

    # Simulate (non-executing)
    sim = planning.simulate_plan(plan.plan_id)
    assert sim.ready_for_approval is True
    assert len(sim.ordered_step_ids) == 6

    # Approve and verify immutability
    approved = planning.approve_plan(plan.plan_id, expected_revision=plan.revision)
    assert approved.state == "approved"
    with pytest.raises(ValueError, match="immutable"):
        planning.add_step(plan_id=approved.plan_id, title="Extra", description="x", step_kind="analysis")

    # Revise creates new draft/ready-for-review plan superseding approved
    revised = planning.revise_plan(approved.plan_id)
    assert revised.plan_version == 2
    assert revised.supersedes_plan_id == approved.plan_id
    assert planning.get_plan(approved.plan_id).state == "superseded"  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_cycle_detection_self_dependency_and_limits(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)

    req = routing.create_task_request(
        request_text="Write Python unit tests for sorting.",
        project_id="proj-1",
    )
    routing.classify_task_request(req.task_request_id)
    plan = planning.create_plan(task_request_id=req.task_request_id)
    first_id = plan.steps[0].plan_step_id
    last_id = plan.steps[-1].plan_step_id

    # Self dependency rejected
    with pytest.raises(ValueError, match="Self-dependency"):
        planning.add_dependency(
            plan_id=plan.plan_id,
            predecessor_step_id=first_id,
            successor_step_id=first_id,
        )

    # Cycle rejected (last -> first)
    with pytest.raises(ValueError, match="Cycle detected"):
        planning.add_dependency(
            plan_id=plan.plan_id,
            predecessor_step_id=last_id,
            successor_step_id=first_id,
        )


@pytest.mark.asyncio
async def test_critical_risk_blocked_and_expiration(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)

    req = routing.create_task_request(
        request_text="Draft a product announcement.",
        project_id="proj-1",
    )
    routing.classify_task_request(req.task_request_id)
    plan = planning.create_plan(task_request_id=req.task_request_id)

    # Adding a critical step blocks approval
    with_crit = planning.add_step(
        plan_id=plan.plan_id,
        title="Unsafe step",
        description="Critical risk test",
        step_kind="configuration",
        risk_level="critical",
    )
    with pytest.raises(ValueError, match="blocked"):
        planning.approve_plan(with_crit.plan_id, expected_revision=with_crit.revision)

    # Force expiration on a fresh ready-for-review plan
    plan2 = planning.create_plan(task_request_id=req.task_request_id)
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "UPDATE sovereign_execution_plans SET expires_at = '2020-01-01T00:00:00+00:00' WHERE plan_id = ?",
            (plan2.plan_id,),
        )
        conn.commit()
    expired = planning.get_plan(plan2.plan_id)
    assert expired is not None
    assert expired.state == "expired"


@pytest.mark.asyncio
async def test_planning_api_endpoints(tmp_path: Path) -> None:
    await _setup_db(tmp_path)
    token = "p" * 32
    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(token),
        data_dir=str(tmp_path),
    )
    app = create_app(settings)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app, base_url="http://127.0.0.1") as client:
        r_req = client.post(
            "/api/v1/task-requests",
            headers=headers,
            json={"request_text": "Write Python code to validate JSON schemas.", "project_id": "proj-1"},
        )
        req_id = r_req.json()["task_request"]["task_request_id"]
        client.post(f"/api/v1/task-requests/{req_id}/classify", headers=headers)

        r_plan = client.post(
            f"/api/v1/task-requests/{req_id}/plans",
            headers=headers,
            json={"strategy": "deterministic-template"},
        )
        assert r_plan.status_code == 200
        plan = r_plan.json()["plan"]
        plan_id = plan["plan_id"]

        r_sim = client.post(f"/api/v1/plans/{plan_id}/simulate", headers=headers)
        assert r_sim.status_code == 200
        assert r_sim.json()["simulation"]["ready_for_approval"] is True

        r_app = client.post(
            f"/api/v1/plans/{plan_id}/approve",
            headers=headers,
            json={"expected_revision": plan["revision"]},
        )
        assert r_app.status_code == 200
        assert r_app.json()["plan"]["state"] == "approved"


@pytest.mark.asyncio
async def test_planning_evaluation_fixtures_120_cases(tmp_path: Path) -> None:
    """
    120-item evaluation suite:
    20 coding, 15 writing, 15 research, 10 business, 10 SEO,
    10 model-development, 10 dataset, 10 ambiguous blocked,
    10 high-risk, 10 dependency-cycle fixtures.
    """
    db_path = await _setup_db(tmp_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)

    counts = {
        "coding": 20,
        "writing": 15,
        "research": 15,
        "business": 10,
        "seo": 10,
        "model_dev": 10,
        "dataset": 10,
    }
    prompts = {
        "coding": lambda i: f"Write Python function #{i} with tests",
        "writing": lambda i: f"Write an article #{i} on local AI",
        "research": lambda i: f"Research and compare local models #{i}",
        "business": lambda i: f"Draft an executive summary #{i}",
        "seo": lambda i: f"Run SEO keyword analysis #{i}",
        "model_dev": lambda i: f"Benchmark model quantization GGUF #{i}",
        "dataset": lambda i: f"Clean dataset jsonl rows #{i}",
    }

    total_checked = 0
    for cat, n in counts.items():
        for i in range(n):
            req = routing.create_task_request(request_text=prompts[cat](i), request_origin="test-fixture")
            routing.classify_task_request(req.task_request_id)
            plan = planning.create_plan(task_request_id=req.task_request_id)
            assert 1 <= len(plan.steps) <= MAX_PLAN_STEPS
            total_checked += 1

    # 10 ambiguous blocked plans
    for _ in range(10):
        req = routing.create_task_request(request_text="help", request_origin="test-fixture")
        routing.classify_task_request(req.task_request_id)
        with pytest.raises(ValueError, match="clarification"):
            planning.create_plan(task_request_id=req.task_request_id)
        total_checked += 1

    # 10 high-risk plans (critical step blocks approval)
    for i in range(10):
        req = routing.create_task_request(request_text=f"Write Python script #{i}", request_origin="test-fixture")
        routing.classify_task_request(req.task_request_id)
        plan = planning.create_plan(task_request_id=req.task_request_id)
        crit = planning.add_step(
            plan_id=plan.plan_id,
            title="Critical op",
            description="High risk",
            step_kind="configuration",
            risk_level="critical",
        )
        with pytest.raises(ValueError, match="blocked"):
            planning.approve_plan(crit.plan_id, expected_revision=crit.revision)
        total_checked += 1

    # 10 dependency-cycle fixtures
    for i in range(10):
        s1 = PlanStepRecord(
            plan_step_id=f"s1-{i}", plan_id="p", sequence_hint=10, title="A", description="",
            step_kind="analysis", required_capabilities=[], preferred_route_type=None,
            preferred_target_id=None, input_bindings=[], expected_outputs=[], dependencies=[],
            risk_level="low", requires_human_confirmation=False, requires_human_review=False,
            estimated_effort="small", state="proposed", revision=1, created_at="", updated_at="",
        )
        s2 = PlanStepRecord(
            plan_step_id=f"s2-{i}", plan_id="p", sequence_hint=20, title="B", description="",
            step_kind="analysis", required_capabilities=[], preferred_route_type=None,
            preferred_target_id=None, input_bindings=[], expected_outputs=[], dependencies=[],
            risk_level="low", requires_human_confirmation=False, requires_human_review=False,
            estimated_effort="small", state="proposed", revision=1, created_at="", updated_at="",
        )
        d1 = PlanDependencyRecord(dependency_id="d1", plan_id="p", predecessor_step_id=s1.plan_step_id, successor_step_id=s2.plan_step_id, created_at="")
        d2 = PlanDependencyRecord(dependency_id="d2", plan_id="p", predecessor_step_id=s2.plan_step_id, successor_step_id=s1.plan_step_id, created_at="")
        ok, errs, _ = validate_dependency_graph([s1, s2], [d1, d2])
        assert not ok
        assert any("Cycle" in e for e in errs)
        total_checked += 1

    assert total_checked == 120
