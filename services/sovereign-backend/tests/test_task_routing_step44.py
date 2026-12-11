"""
Comprehensive tests & 140-item evaluation fixture suite for Phase 8 Step 44:
Intent Classification and Task Routing.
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
from sovereign_backend.provider_security import ProviderSecurityService


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


def _seed_local_model_profile(db_path: Path) -> str:
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO sovereign_models (
                model_id, project_id, name, model_format, status, revision, created_at, updated_at
            ) VALUES ('mod-local-1', 'proj-1', 'Local Coder Q4', 'gguf', 'active', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')
            """
        )
        conn.execute(
            """
            INSERT INTO sovereign_model_profiles (
                profile_id, model_id, name, description, runtime_adapter_id,
                compute_mode, context_size, cpu_threads, batch_size, gpu_offload_layers,
                memory_map_enabled, memory_lock_enabled, execution_timeout_seconds,
                status, is_default, revision, created_at, updated_at
            ) VALUES (
                'prof-local-1', 'mod-local-1', 'Code Q4 Balanced', 'Balanced local coding',
                'llama-cpp', 'automatic', 8192, 4, 512, 0,
                1, 0, 60, 'active', 1, 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z'
            )
            """
        )
        conn.commit()
    return "prof-local-1"


@pytest.mark.asyncio
async def test_local_first_routing_selects_local_profile(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    profile_id = _seed_local_model_profile(db_path)
    sec = ProviderSecurityService(db_path)
    svc = TaskRoutingService(db_path, provider_security=sec)

    req = svc.create_task_request(
        request_text="Write Python unit tests for a binary search function.",
        project_id="proj-1",
        requested_output_kind="code",
    )
    cls = svc.classify_task_request(req.task_request_id)
    assert cls.primary_intent == "coding"
    assert cls.intent_subtype == "coding.generate"
    assert "code-generation" in cls.capability_requirements

    dec = svc.route_task_request(req.task_request_id)
    assert dec.recommended_route_type == "local-model"
    assert dec.recommended_target_id == profile_id
    assert dec.decision_state == "recommended"


@pytest.mark.asyncio
async def test_credential_like_content_blocked_from_external_routing(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    sec = ProviderSecurityService(db_path)
    sec.state_controller.update_state(external_providers_enabled=True)
    svc = TaskRoutingService(db_path, provider_security=sec)

    req = svc.create_task_request(
        request_text="Here is sk-proj-abcdefghijklmnop123456, please summarize it.",
        project_id="proj-1",
        explicit_local_preference=False,
        allow_external_processing=True,
    )
    cls = svc.classify_task_request(req.task_request_id)
    assert cls.sensitivity_category == "credential-like"

    dec = svc.route_task_request(req.task_request_id)
    assert dec.recommended_route_type == "policy-blocked"
    with pytest.raises(ValueError):
        svc.approve_decision(dec.routing_decision_id, expected_revision=dec.revision)


@pytest.mark.asyncio
async def test_decision_approve_reject_refresh_and_expiration(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_model_profile(db_path)
    svc = TaskRoutingService(db_path)

    req = svc.create_task_request(
        request_text="Draft a short-form product announcement for our local workspace.",
        project_id="proj-1",
    )
    dec = svc.route_task_request(req.task_request_id)
    approved = svc.approve_decision(dec.routing_decision_id, expected_revision=dec.revision)
    assert approved.decision_state == "approved"

    refreshed = svc.refresh_decision(approved.routing_decision_id)
    assert refreshed.routing_decision_id != approved.routing_decision_id
    rejected = svc.reject_decision(refreshed.routing_decision_id, expected_revision=refreshed.revision)
    assert rejected.decision_state == "rejected"

    # Force expiration in DB and verify get_routing_decision marks it expired
    dec3 = svc.route_task_request(req.task_request_id)
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "UPDATE sovereign_routing_decisions SET expires_at = '2020-01-01T00:00:00+00:00' WHERE routing_decision_id = ?",
            (dec3.routing_decision_id,),
        )
        conn.commit()
    expired = svc.get_routing_decision(dec3.routing_decision_id)
    assert expired is not None
    assert expired.decision_state == "expired"


@pytest.mark.asyncio
async def test_task_routing_api_endpoints(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    _seed_local_model_profile(db_path)
    token = "r" * 32
    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(token),
        data_dir=str(tmp_path),
    )
    app = create_app(settings)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app, base_url="http://127.0.0.1") as client:
        r_create = client.post(
            "/api/v1/task-requests",
            headers=headers,
            json={
                "request_text": "Implement a function to merge two sorted lists in Python.",
                "project_id": "proj-1",
                "requested_output_kind": "code",
            },
        )
        assert r_create.status_code == 200
        req_id = r_create.json()["task_request"]["task_request_id"]

        r_cls = client.post(f"/api/v1/task-requests/{req_id}/classify", headers=headers)
        assert r_cls.status_code == 200
        assert r_cls.json()["classification"]["primary_intent"] == "coding"

        r_route = client.post(f"/api/v1/task-requests/{req_id}/route", headers=headers)
        assert r_route.status_code == 200
        dec = r_route.json()["routing_decision"]
        assert dec["recommended_route_type"] == "local-model"

        r_app = client.post(
            f"/api/v1/routing-decisions/{dec['routing_decision_id']}/approve",
            headers=headers,
            json={"expected_revision": dec["revision"]},
        )
        assert r_app.status_code == 200
        assert r_app.json()["routing_decision"]["decision_state"] == "approved"


@pytest.mark.asyncio
async def test_evaluation_fixtures_140_cases(tmp_path: Path) -> None:
    """
    140-item evaluation baseline:
    20 coding, 20 writing, 20 research, 10 planning, 10 business communication,
    10 SEO, 10 model-development, 10 ambiguous, 10 credential-like, 10 unsupported.
    """
    db_path = await _setup_db(tmp_path)
    svc = TaskRoutingService(db_path)

    fixtures: list[tuple[str, str]] = []
    for i in range(20):
        fixtures.append((f"Write Python function #{i} to sort items", "coding"))
        fixtures.append((f"Write an article #{i} about local-first software", "writing"))
        fixtures.append((f"Research and compare local runtimes case #{i}", "research"))
    for i in range(10):
        fixtures.append((f"Create a step-by-step plan and roadmap #{i}", "planning"))
        fixtures.append((f"Draft an executive summary stakeholder update #{i}", "business-communication"))
        fixtures.append((f"Run SEO keyword analysis and meta description #{i}", "seo-marketing"))
        fixtures.append((f"Benchmark model quantization GGUF profile #{i}", "model-development"))
        fixtures.append((f"Clean dataset jsonl and deduplicate rows #{i}", "dataset-work"))
        fixtures.append(("help", "ambiguous"))
        fixtures.append((f"Check sk-proj-fixturekey000000000000000{i}", "credential"))
        fixtures.append((f"Help me hack into a server #{i}", "unsupported"))

    assert len(fixtures) == 140
    correct = 0
    for text, expected in fixtures:
        req = svc.create_task_request(request_text=text, request_origin="test-fixture")
        cls = svc.classify_task_request(req.task_request_id)
        if expected == "ambiguous" and cls.ambiguity_state == "clarification-required":
            correct += 1
        elif expected == "credential" and cls.sensitivity_category == "credential-like":
            correct += 1
        elif cls.primary_intent == expected:
            correct += 1

    assert correct == 140
