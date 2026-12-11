"""
Comprehensive & adversarial tests for Phase 8 Step 48:
Permission and Human-Approval Gates.
"""
from __future__ import annotations

from pathlib import Path
import sqlite3

from fastapi.testclient import TestClient
from pydantic import SecretStr
import pytest

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.app import create_app
from sovereign_backend.authorization import AuthorizationService
from sovereign_backend.authorization.approval_gates import validate_approval_conditions
from sovereign_backend.authorization.models import ResourceScope
from sovereign_backend.authorization.permission_registry import get_permission_availability
from sovereign_backend.authorization.resource_scopes import validate_resource_scope
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.orchestration import TaskRoutingService
from sovereign_backend.planning import PlanningService
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.selection import ModelSelectionService


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


def _seed_local_profile(db_path: Path) -> str:
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO sovereign_models (
                model_id, project_id, name, model_format, status, revision, created_at, updated_at
            ) VALUES ('mod-auth-1', 'proj-1', 'Local Coder Q4', 'gguf', 'active', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO sovereign_model_profiles (
                profile_id, model_id, name, description, runtime_adapter_id,
                compute_mode, context_size, cpu_threads, batch_size, gpu_offload_layers,
                memory_map_enabled, memory_lock_enabled, execution_timeout_seconds,
                status, is_default, revision, created_at, updated_at
            ) VALUES (
                'prof-auth-1', 'mod-auth-1', 'Balanced Profile', 'Balanced',
                'llama-cpp', 'automatic', 8192, 4, 512, 0,
                1, 0, 60, 'active', 1, 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z'
            )
            """
        )
        conn.commit()
    return "prof-auth-1"


@pytest.mark.asyncio
async def test_deny_by_default_approval_single_use_and_adversarial_checks(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_profile(db_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)
    agents = AgentRegistryService(db_path)
    sec = ProviderSecurityService(db_path)
    sel = ModelSelectionService(db_path, provider_security=sec, agent_registry=agents)
    auth = AuthorizationService(db_path, provider_security=sec, agent_registry=agents)

    treq = routing.create_task_request(request_text="Summarize local privacy controls.", project_id="proj-1")
    routing.classify_task_request(treq.task_request_id)
    plan = planning.create_plan(task_request_id=treq.task_request_id)
    approved_plan = planning.approve_plan(plan.plan_id, expected_revision=plan.revision)
    step_id = approved_plan.steps[0].plan_step_id

    agents.enable_agent("general-assistant")
    sreq = sel.create_selection_request(plan_step_id=step_id, agent_id="general-assistant", skill_id="text.answer")
    sdec = sel.evaluate_selection(sreq.selection_request_id)

    # First call awaits human approval
    dec1 = auth.evaluate_or_request_authorization(
        plan_step_id=step_id,
        selection_decision_id=sdec.selection_decision_id,
    )
    assert dec1.decision == "awaiting-human-approval"
    assert len(dec1.approval_requests) >= 1
    ap_req = dec1.approval_requests[0]

    # Adversarial: approve without confirmation=True fails
    with pytest.raises(ValueError, match="confirmation"):
        auth.approve_request(ap_req.approval_request_id, expected_revision=ap_req.revision, confirmation=False)

    # Adversarial: unsupported condition fails
    with pytest.raises(ValueError, match="Unsupported"):
        validate_approval_conditions({"arbitrary_shell": "rm -rf"})

    # Approve with machine-enforceable condition
    approved_ap = auth.approve_request(
        ap_req.approval_request_id,
        expected_revision=ap_req.revision,
        conditions={"max_output_tokens": 512},
        confirmation=True,
    )
    assert approved_ap.status == "approved-with-conditions"

    # Re-evaluate issues single-use grant
    dec2 = auth.evaluate_or_request_authorization(
        plan_step_id=step_id,
        selection_decision_id=sdec.selection_decision_id,
    )
    assert dec2.decision == "allowed-with-conditions"
    assert dec2.grant is not None
    grant_id = dec2.grant.authorization_grant_id

    # Adversarial: cannot consume grant for another step, agent, or skill
    with pytest.raises(ValueError, match="subject mismatch"):
        auth.consume_grant(grant_id, plan_step_id="other-step", agent_id="general-assistant", skill_id="text.answer")
    with pytest.raises(ValueError, match="subject mismatch"):
        auth.consume_grant(grant_id, plan_step_id=step_id, agent_id="coding-agent", skill_id="text.answer")

    # Consume once succeeds
    consumed = auth.consume_grant(grant_id, plan_step_id=step_id, agent_id="general-assistant", skill_id="text.answer")
    assert consumed.status == "consumed"

    # Adversarial: cannot reuse consumed grant
    with pytest.raises(ValueError, match="not active"):
        auth.consume_grant(grant_id, plan_step_id=step_id, agent_id="general-assistant", skill_id="text.answer")


def test_adversarial_permissions_and_scopes() -> None:
    assert get_permission_availability("future-file.write") == "future"
    assert get_permission_availability("future-system.modify") == "blocked"
    assert get_permission_availability("undeclared.perm") == "unavailable"

    with pytest.raises(ValueError, match="Wildcard"):
        validate_resource_scope(
            ResourceScope(resource_kind="project", resource_id="*", ownership_constraint="x", access_boundary="y")
        )


@pytest.mark.asyncio
async def test_authorization_api_endpoints_and_revocation(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_profile(db_path)
    token = "z" * 32
    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(token),
        data_dir=str(tmp_path),
    )
    app = create_app(settings)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app, base_url="http://127.0.0.1") as client:
        r_pol = client.get("/api/v1/authorization/policies", headers=headers)
        assert r_pol.status_code == 200
        assert "permission_registry_version" in r_pol.json()["policies"]

        r_req = client.post(
            "/api/v1/task-requests",
            headers=headers,
            json={"request_text": "Summarize local privacy controls.", "project_id": "proj-1"},
        )
        req_id = r_req.json()["task_request"]["task_request_id"]
        client.post(f"/api/v1/task-requests/{req_id}/classify", headers=headers)
        plan = client.post(
            f"/api/v1/task-requests/{req_id}/plans",
            headers=headers,
            json={"strategy": "deterministic-template"},
        ).json()["plan"]
        client.post(
            f"/api/v1/plans/{plan['plan_id']}/approve",
            headers=headers,
            json={"expected_revision": plan["revision"]},
        )
        client.post("/api/v1/agents/general-assistant/enable", headers=headers, json={"confirm_high_risk": False})
        step_id = plan["steps"][0]["plan_step_id"]
        sel_req = client.post(
            f"/api/v1/plan-steps/{step_id}/selection",
            headers=headers,
            json={"agent_id": "general-assistant", "skill_id": "text.answer"},
        ).json()["selection_request"]
        sel_dec = client.post(
            f"/api/v1/selection-requests/{sel_req['selection_request_id']}/evaluate",
            headers=headers,
        ).json()["selection_decision"]

        r_auth = client.post(
            f"/api/v1/plan-steps/{step_id}/authorization",
            headers=headers,
            json={"selection_decision_id": sel_dec["selection_decision_id"]},
        )
        assert r_auth.status_code == 200
        assert r_auth.json()["authorization"]["decision"] == "awaiting-human-approval"
        ap_id = r_auth.json()["authorization"]["approval_requests"][0]["approval_request_id"]
        ap_rev = r_auth.json()["authorization"]["approval_requests"][0]["revision"]

        r_app = client.post(
            f"/api/v1/approval-requests/{ap_id}/approve",
            headers=headers,
            json={"expected_revision": ap_rev, "confirmation": True},
        )
        assert r_app.status_code == 200

        r_auth2 = client.post(
            f"/api/v1/plan-steps/{step_id}/authorization",
            headers=headers,
            json={"selection_decision_id": sel_dec["selection_decision_id"]},
        )
        assert r_auth2.status_code == 200
        grant = r_auth2.json()["authorization"]["grant"]
        assert grant["status"] == "active"

        r_rev = client.post(
            f"/api/v1/authorization-grants/{grant['authorization_grant_id']}/revoke",
            headers=headers,
            json={"expected_revision": grant["revision"]},
        )
        assert r_rev.status_code == 200
        assert r_rev.json()["grant"]["status"] == "revoked"
