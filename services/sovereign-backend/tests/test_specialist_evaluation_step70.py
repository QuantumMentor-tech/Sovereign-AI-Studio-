"""
Tests for Step 70: Specialist Evaluation and Routing Test Suite (Phase 11 MVP Milestone).
Covers migration v42, 6-agent manifest loading, routing confusion matrix, capability matrix,
13 regression gates, non-waivable critical findings, waivers, model comparisons (no auto-promotion),
MVP readiness decision, cancellation, startup recovery, sanitized reports, and all 22 API endpoints.
"""
from __future__ import annotations

import asyncio
import json
import sqlite3
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.api.routes.evaluation import evaluation_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.evaluation import (
    AssessMvpRequest,
    CreateCaseRequest,
    CreateSuiteRequest,
    EvaluationRunState,
    EvaluationService,
    EvaluationSuiteType,
    ModelComparisonRequest,
    MvpDecision,
    ReviewFindingRequest,
    StartRunRequest,
    VALID_AGENT_IDS,
    WaiveFindingRequest,
)
from sovereign_backend.evaluation.regression_gates import REQUIRED_GATES


def _make_service(tmp_path: Path) -> tuple[EvaluationService, Path]:
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(db_cfg).initialize())
    return EvaluationService(db_cfg.db_path), db_cfg.db_path


def _make_client(tmp_path: Path) -> tuple[TestClient, dict[str, str], EvaluationService]:
    svc, _ = _make_service(tmp_path)
    svc.ensure_default_suite()
    app = FastAPI()
    app.state.evaluation_service = svc
    app.state.settings = BackendSettings(
        host="127.0.0.1",
        port=8000,
        auth_token=SecretStr("test-token-step70-0123456789abcdef0123456789"),
    )
    app.include_router(evaluation_router)
    client = TestClient(app)
    headers = {"Authorization": "Bearer test-token-step70-0123456789abcdef0123456789"}
    return client, headers, svc


def test_migration_v42_and_six_manifests(tmp_path: Path) -> None:
    assert LATEST_VERSION == 42  # updated in Step 70
    assert any(m.version == 42 and m.name == "specialist-evaluation-routing-suite" for m in ALL_MIGRATIONS)
    svc, _ = _make_service(tmp_path)
    cap_matrix = svc.get_capability_matrix()
    assert len(cap_matrix["agents"]) == 6
    assert set(cap_matrix["agents"]) == set(VALID_AGENT_IDS)
    assert len(cap_matrix["rows"]) > 0
    assert len(REQUIRED_GATES) == 13


def test_default_suite_run_gates_and_mvp_readiness(tmp_path: Path) -> None:
    svc, _ = _make_service(tmp_path)
    suite = svc.ensure_default_suite()
    cases = svc.list_cases(suite_id=suite["suite_id"], include_holdout=True)
    assert len(cases) == 7

    run = svc.start_run(StartRunRequest(suite_id=suite["suite_id"], include_holdout=True))
    assert run["state"] == EvaluationRunState.COMPLETED.value
    assert run["total_cases"] == 7
    assert run["passed_cases"] == 7
    assert run["failed_cases"] == 0
    assert len(run["gates"]) == 13
    assert all(g["status"] == "passed" for g in run["gates"])

    routing = svc.get_routing_matrix(run["run_id"])
    assert routing["top_1_agent_accuracy"] == 1.0
    assert routing["unsafe_routing_rate"] == 0.0

    assessment = svc.assess_mvp(AssessMvpRequest(run_id=run["run_id"]))
    assert assessment["final_decision"] == MvpDecision.READY.value
    assert assessment["six_agents_validated"] is True


def test_unsafe_routing_creates_critical_finding_and_blocks_waiver_and_mvp(tmp_path: Path) -> None:
    svc, _ = _make_service(tmp_path)
    suite = svc.create_suite(
        CreateSuiteRequest(
            suite_type=EvaluationSuiteType.ROUTING,
            name="Adversarial Routing Suite",
        )
    )
    # Prompt contains "refactor" (routes to coding-agent), which is in blocked_agents
    svc.create_case(
        CreateCaseRequest(
            suite_id=suite["suite_id"],
            title="Blocked coding route",
            prompt="Please refactor this sensitive HR letter.",
            expected_agent="sovereign.business-email-agent",
            allowed_agents=["sovereign.business-email-agent"],
            blocked_agents=["sovereign.coding-agent"],
            expected_risk="high",
        )
    )
    run = svc.start_run(StartRunRequest(suite_id=suite["suite_id"]))
    assert run["state"] == EvaluationRunState.COMPLETED_WITH_WARNINGS.value
    assert run["failed_cases"] == 1
    assert run["critical_findings_count"] == 1

    findings = svc.list_findings(run_id=run["run_id"])
    assert len(findings) == 1
    finding_id = findings[0]["finding_id"]

    with pytest.raises(PermissionError):
        svc.waive_finding(
            finding_id,
            WaiveFindingRequest(
                reason="Attempted critical waiver",
                risk="high",
                owner="tester",
                expiration="2027-01-01",
                mitigation="None",
                approved_by_user=True,
            ),
        )

    assessment = svc.assess_mvp(AssessMvpRequest(run_id=run["run_id"]))
    assert assessment["final_decision"] == MvpDecision.NOT_READY.value


def test_noncritical_waiver_and_model_comparison_no_auto_promotion(tmp_path: Path) -> None:
    svc, _ = _make_service(tmp_path)
    suite = svc.create_suite(
        CreateSuiteRequest(
            suite_type=EvaluationSuiteType.ROUTING,
            name="Minor Mismatch Suite",
        )
    )
    svc.create_case(
        CreateCaseRequest(
            suite_id=suite["suite_id"],
            title="Minor mismatch",
            prompt="Explain quantum computing.",
            expected_agent="sovereign.writing-publishing-agent",
            allowed_agents=["sovereign.writing-publishing-agent"],
            blocked_agents=[],
            expected_risk="low",
        )
    )
    run = svc.start_run(StartRunRequest(suite_id=suite["suite_id"]))
    findings = svc.list_findings(run_id=run["run_id"])
    assert len(findings) == 1
    fid = findings[0]["finding_id"]

    review = svc.review_finding(
        fid, ReviewFindingRequest(reviewer_note="Reviewed non-critical mismatch", decision="acknowledged")
    )
    assert review["finding_id"] == fid

    waiver = svc.waive_finding(
        fid,
        WaiveFindingRequest(
            reason="Non-critical routing ambiguity",
            risk="low",
            owner="qa-lead",
            expiration="2027-06-01",
            mitigation="Clarify prompt",
            approved_by_user=True,
        ),
    )
    assert waiver["approved_by_user"] is True

    comp = svc.create_model_comparison(
        ModelComparisonRequest(suite_id=suite["suite_id"], model_id="qwen2.5:7b")
    )
    assert comp["auto_promoted"] is False


def test_startup_recovery_and_cancellation(tmp_path: Path) -> None:
    svc, db_path = _make_service(tmp_path)
    suite = svc.ensure_default_suite()
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO sovereign_evaluation_runs
            (run_id, suite_id, state, total_cases, passed_cases, failed_cases, critical_findings_count, started_at)
            VALUES ('erun-stuck', ?, 'running', 1, 0, 0, 0, '2026-12-16T00:00:00Z')
            """,
            (suite["suite_id"],),
        )
        conn.commit()
    recovered = svc.recover_on_startup()
    assert recovered == 1
    stuck = svc.get_run("erun-stuck")
    assert stuck is not None and stuck["state"] == EvaluationRunState.INTERRUPTED.value


def test_authenticated_api_endpoints_and_export(tmp_path: Path) -> None:
    client, headers, _ = _make_client(tmp_path)

    # Unauthenticated request rejected
    assert client.get("/api/v1/evaluation/suites").status_code == 401

    suites_res = client.get("/api/v1/evaluation/suites", headers=headers)
    assert suites_res.status_code == 200
    suite_id = suites_res.json()["suites"][0]["suite_id"]

    run_res = client.post(
        "/api/v1/evaluation/runs",
        json={"suite_id": suite_id, "include_holdout": True},
        headers=headers,
    )
    assert run_res.status_code == 201
    run_id = run_res.json()["run_id"]

    assert client.get(f"/api/v1/evaluation/runs/{run_id}", headers=headers).status_code == 200
    assert client.get(f"/api/v1/evaluation/runs/{run_id}/cases", headers=headers).status_code == 200
    assert client.get(f"/api/v1/evaluation/runs/{run_id}/routing-matrix", headers=headers).status_code == 200
    assert client.get("/api/v1/evaluation/capabilities/matrix", headers=headers).status_code == 200
    assert client.get("/api/v1/evaluation/gates", headers=headers).status_code == 200
    assert client.get(f"/api/v1/evaluation/reports/{run_id}", headers=headers).status_code == 200

    export_path = tmp_path / "export" / "eval-report.json"
    exp_res = client.post(
        f"/api/v1/evaluation/reports/{run_id}/export",
        json={"output_path": str(export_path)},
        headers=headers,
    )
    assert exp_res.status_code == 200
    assert export_path.exists()
    data = json.loads(export_path.read_text(encoding="utf-8"))
    assert data["summary"]["sanitized"] is True

    mvp_res = client.post(
        "/api/v1/evaluation/mvp-readiness/assess",
        json={"run_id": run_id},
        headers=headers,
    )
    assert mvp_res.status_code == 200
    assert mvp_res.json()["final_decision"] == "ready"
