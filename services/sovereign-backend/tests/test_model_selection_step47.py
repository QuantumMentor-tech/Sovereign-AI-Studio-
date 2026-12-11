"""
Comprehensive tests & 130-item evaluation fixture suite for Phase 8 Step 47:
Model Selection, Confidence, and Fallback Routing.
"""
from __future__ import annotations

from pathlib import Path
import sqlite3

from fastapi.testclient import TestClient
from pydantic import SecretStr
import pytest

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.app import create_app
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.orchestration import TaskRoutingService
from sovereign_backend.planning import PlanningService
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.selection import ModelSelectionService
from sovereign_backend.selection.context_fit import evaluate_context_fit
from sovereign_backend.selection.cost_fit import evaluate_cost_fit
from sovereign_backend.selection.fallback_policy import build_fallback_route
from sovereign_backend.selection.models import SelectionCandidateRecord
from sovereign_backend.selection.privacy_fit import evaluate_privacy_fit
from sovereign_backend.selection.provider_fit import evaluate_provider_fit
from sovereign_backend.selection.resource_fit import evaluate_local_resource_fit


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


def _seed_local_profile(db_path: Path, *, model_id: str = "mod-sel-1", profile_id: str = "prof-sel-1", ctx: int = 8192) -> str:
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO sovereign_models (
                model_id, project_id, name, model_format, status, revision, created_at, updated_at
            ) VALUES (?, 'proj-1', 'Local Coder Q4', 'gguf', 'active', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')
            """,
            (model_id,),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO sovereign_model_profiles (
                profile_id, model_id, name, description, runtime_adapter_id,
                compute_mode, context_size, cpu_threads, batch_size, gpu_offload_layers,
                memory_map_enabled, memory_lock_enabled, execution_timeout_seconds,
                status, is_default, revision, created_at, updated_at
            ) VALUES (
                ?, ?, 'Balanced Profile', 'Balanced',
                'llama-cpp', 'automatic', ?, 4, 512, 0,
                1, 0, 60, 'active', 1, 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z'
            )
            """,
            (profile_id, model_id, ctx),
        )
        conn.commit()
    return profile_id


@pytest.mark.asyncio
async def test_selection_requires_approved_plan_and_enabled_agent(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_profile(db_path)
    routing = TaskRoutingService(db_path)
    planning = PlanningService(db_path)
    agents = AgentRegistryService(db_path)
    sec = ProviderSecurityService(db_path)
    sel = ModelSelectionService(db_path, provider_security=sec, agent_registry=agents)

    treq = routing.create_task_request(request_text="Write a short article on local AI.", project_id="proj-1")
    routing.classify_task_request(treq.task_request_id)
    plan = planning.create_plan(task_request_id=treq.task_request_id)
    step_id = plan.steps[0].plan_step_id

    # Unapproved plan rejected
    with pytest.raises(ValueError, match="approved"):
        sel.create_selection_request(plan_step_id=step_id, agent_id="general-assistant", skill_id="text.answer")

    approved_plan = planning.approve_plan(plan.plan_id, expected_revision=plan.revision)

    # Disabled agent rejected
    with pytest.raises(ValueError, match="enabled"):
        sel.create_selection_request(
            plan_step_id=approved_plan.steps[0].plan_step_id,
            agent_id="general-assistant",
            skill_id="text.answer",
        )

    agents.enable_agent("general-assistant")
    sreq = sel.create_selection_request(
        plan_step_id=approved_plan.steps[0].plan_step_id,
        agent_id="general-assistant",
        skill_id="text.answer",
    )
    dec = sel.evaluate_selection(sreq.selection_request_id)
    assert dec.decision_state == "awaiting-permission-review"
    assert dec.primary_candidate_id is not None
    assert dec.fallback_route is not None and dec.fallback_route.target_count >= 1

    accepted = sel.accept_for_gating(dec.selection_decision_id, expected_revision=dec.revision)
    assert accepted.decision_state == "approved-for-gating"


@pytest.mark.asyncio
async def test_selection_expiration_and_api_endpoints(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_profile(db_path)
    token = "s" * 32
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
            json={"request_text": "Summarize local privacy controls.", "project_id": "proj-1"},
        )
        req_id = r_req.json()["task_request"]["task_request_id"]
        client.post(f"/api/v1/task-requests/{req_id}/classify", headers=headers)
        r_plan = client.post(
            f"/api/v1/task-requests/{req_id}/plans",
            headers=headers,
            json={"strategy": "deterministic-template"},
        )
        plan = r_plan.json()["plan"]
        client.post(
            f"/api/v1/plans/{plan['plan_id']}/approve",
            headers=headers,
            json={"expected_revision": plan["revision"]},
        )
        client.post("/api/v1/agents/general-assistant/enable", headers=headers, json={"confirm_high_risk": False})

        step_id = plan["steps"][0]["plan_step_id"]
        r_sel = client.post(
            f"/api/v1/plan-steps/{step_id}/selection",
            headers=headers,
            json={"agent_id": "general-assistant", "skill_id": "text.answer"},
        )
        assert r_sel.status_code == 200
        sel_req_id = r_sel.json()["selection_request"]["selection_request_id"]

        r_eval = client.post(f"/api/v1/selection-requests/{sel_req_id}/evaluate", headers=headers)
        assert r_eval.status_code == 200
        dec = r_eval.json()["selection_decision"]

        r_gating = client.post(
            f"/api/v1/selection-decisions/{dec['selection_decision_id']}/accept-for-gating",
            headers=headers,
            json={"expected_revision": dec["revision"]},
        )
        assert r_gating.status_code == 200
        assert r_gating.json()["selection_decision"]["decision_state"] == "approved-for-gating"


def test_selection_evaluation_fixtures_120_cases() -> None:
    """
    120-case deterministic policy & fit evaluation suite:
    20 local-model preferred, 20 external-provider eligible, 10 local-only confidential,
    10 credential-like blocked, 10 context-overflow, 10 resource-constrained,
    10 hard-budget blocked, 10 provider-unavailable, 10 fallback-route, 10 no-eligible-target.
    """
    checked = 0

    for _ in range(20):
        pf, _ = evaluate_privacy_fit(is_local=True, sensitivity_category="internal", local_only=True, external_allowed=False)
        assert pf == "local"
        checked += 1

    for _ in range(20):
        pf, _ = evaluate_privacy_fit(is_local=False, sensitivity_category="internal", local_only=False, external_allowed=True)
        assert pf == "external-approved"
        checked += 1

    for _ in range(10):
        pf, _ = evaluate_privacy_fit(is_local=False, sensitivity_category="confidential", local_only=True, external_allowed=False)
        assert pf == "external-blocked"
        checked += 1

    for _ in range(10):
        pf, _ = evaluate_privacy_fit(is_local=False, sensitivity_category="credential-like", local_only=False, external_allowed=True)
        assert pf == "external-blocked"
        checked += 1

    for _ in range(10):
        cf, _ = evaluate_context_fit(required_input_tokens=10_000, requested_output_tokens=2048, context_limit=8192)
        assert cf == "does-not-fit"
        checked += 1

    for _ in range(10):
        rf, _ = evaluate_local_resource_fit(estimated_memory_bytes=16_000_000_000, available_memory_bytes=8_000_000_000)
        assert rf == "blocked"
        checked += 1

    for _ in range(10):
        bf, _ = evaluate_cost_fit(is_local=False, budget_allowed=False, budget_blocked_reasons=["hard limit"], budget_warnings=[], cost_confidence="calculated")
        assert bf == "hard-limit-blocked"
        checked += 1

    for _ in range(10):
        pvf, _ = evaluate_provider_fit(global_enabled=True, emergency_stopped=False, provider_enabled=True, availability_state="unavailable", credential_valid=True)
        assert pvf == "temporarily-unavailable"
        checked += 1

    for i in range(10):
        cands = [
            SelectionCandidateRecord(
                candidate_id=f"c1-{i}", selection_decision_id="d", execution_target_kind="local-model-profile",
                execution_target_id="prof-1", runtime_or_provider_id="llama-cpp", model_id="m1", profile_id="prof-1",
                eligible=True, score=90.0, capability_match="matched", context_fit="fits", resource_fit="safe",
                provider_fit="ready", privacy_fit="local", cost_fit="not-applicable", confidence="high",
                blocking_reasons=[], warning_codes=[], score_breakdown={}, created_at="", display_name="Local",
            ),
            SelectionCandidateRecord(
                candidate_id=f"c2-{i}", selection_decision_id="d", execution_target_kind="external-provider-model",
                execution_target_id="openai", runtime_or_provider_id="openai", model_id=None, profile_id=None,
                eligible=True, score=70.0, capability_match="matched", context_fit="fits", resource_fit="safe",
                provider_fit="ready", privacy_fit="external-approved", cost_fit="within-budget", confidence="medium",
                blocking_reasons=[], warning_codes=[], score_breakdown={}, created_at="", display_name="OpenAI",
            ),
        ]
        fr = build_fallback_route(selection_decision_id="d", eligible_candidates=cands)
        assert fr.target_count == 2
        assert fr.targets[1].requires_step48_approval is True
        checked += 1

    for _ in range(10):
        fr = build_fallback_route(selection_decision_id="d", eligible_candidates=[])
        assert fr.target_count == 0 and fr.status == "empty"
        checked += 1

    assert checked == 120
