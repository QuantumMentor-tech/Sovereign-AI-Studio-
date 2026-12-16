"""
Comprehensive tests for Phase 10, Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.api.routes.project_memory import project_memory_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.memory import SessionMemoryService
from sovereign_backend.memory.project import (
    ImmutableDecisionError,
    OwnershipValidationError,
    ProjectMemorySafetyError,
    ProjectMemoryService,
    ProjectPromotionError,
)


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    data_dir = tmp_path / "app_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(cfg).initialize())
    return cfg.db_path


@pytest.fixture()
def proj_svc(db_path: Path) -> ProjectMemoryService:
    return ProjectMemoryService(db_path)


@pytest.fixture()
def sess_svc(db_path: Path) -> SessionMemoryService:
    return SessionMemoryService(db_path)


def test_migration_v32_tables_and_no_vectors(db_path: Path) -> None:
    assert LATEST_VERSION == 32
    assert len(ALL_MIGRATIONS) == 32
    with open_connection(db_path) as conn:
        tables = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
    expected = {
        "sovereign_project_memory_settings",
        "sovereign_project_memory_items",
        "sovereign_project_memory_item_revisions",
        "sovereign_project_memory_sources",
        "sovereign_project_memory_promotions",
        "sovereign_project_architecture_decisions",
        "sovereign_project_memory_conflicts",
        "sovereign_project_memory_staleness_checks",
        "sovereign_project_memory_use_records",
        "sovereign_project_memory_exports",
        "sovereign_project_memory_imports",
        "sovereign_project_memory_policy_versions",
    }
    assert expected.issubset(tables)
    assert not any("vector" in t or "embedding" in t or "document_chunk" in t for t in tables)


def test_ownership_isolation_and_safety_boundaries(proj_svc: ProjectMemoryService) -> None:
    # Repository scope requires workspace_id
    with pytest.raises(OwnershipValidationError):
        proj_svc.create_item(
            project_id="p1",
            scope_type="repository",
            repository_id="repo1",
            category="repository-reference",
            title="Repo",
            safe_summary="Main repo",
        )

    # File-role requires workspace/repository scope and relative path
    with pytest.raises(OwnershipValidationError):
        proj_svc.create_item(
            project_id="p1",
            scope_type="project",
            category="file-role",
            title="Main",
            safe_summary="App entrypoint",
            structured_value={"relative_path": "src/main.py"},
        )

    with pytest.raises(ProjectMemorySafetyError):
        proj_svc.create_item(
            project_id="p1",
            scope_type="workspace",
            workspace_id="ws1",
            category="file-role",
            title="Traversal",
            safe_summary="Bad path",
            structured_value={"relative_path": "../secret.txt"},
        )

    # Core security policy cannot be weakened
    with pytest.raises(ProjectMemorySafetyError):
        proj_svc.create_item(
            project_id="p1",
            category="security-rule",
            title="Disable auth",
            safe_summary="Bypass auth for convenience.",
        )

    # Approved command prohibits raw shell pipelines
    with pytest.raises(ProjectMemorySafetyError):
        proj_svc.create_item(
            project_id="p1",
            category="approved-command",
            title="Run tests",
            safe_summary="pytest && rm -rf /",
        )

    # future-document-ingestion unavailable until Step 61
    with pytest.raises(PermissionError):
        proj_svc.create_item(
            project_id="p1",
            category="project-goal",
            title="Doc",
            safe_summary="From doc",
            source_type="future-document-ingestion",
        )

    # Cross-project isolation
    m1 = proj_svc.create_item(
        project_id="p1",
        category="project-goal",
        title="P1 Goal",
        safe_summary="Build offline runtime.",
    )
    proj_svc.create_item(
        project_id="p2",
        category="project-goal",
        title="P2 Goal",
        safe_summary="Separate project.",
    )
    assert len(proj_svc.list_items("p1")) == 1
    assert proj_svc.get_item("p2", m1["project_memory_id"]) is None

    # Ownership is immutable
    with pytest.raises(OwnershipValidationError):
        proj_svc.update_item("p1", m1["project_memory_id"], scope_type="workspace", workspace_id="ws1")


def test_session_promotion_and_adrs(
    proj_svc: ProjectMemoryService,
    sess_svc: SessionMemoryService,
) -> None:
    sess_svc.update_settings("s_p1", project_id="p1", memory_mode="structured-session-memory")
    cands = sess_svc.extract_candidates(
        "s_p1",
        project_id="p1",
        messages=[{"message_id": "m1", "role": "user", "content": "Decision: use FastAPI for backend."}],
    )
    approved = sess_svc.approve_candidate("s_p1", cands[0]["candidate_id"], expected_revision=cands[0]["revision"])

    # Wrong project rejected
    with pytest.raises(ProjectPromotionError):
        proj_svc.create_promotion(
            project_id="p_other",
            session_id="s_p1",
            session_memory_item_id=approved["memory_item_id"],
            proposed_category="technology-choice",
        )

    promo = proj_svc.create_promotion(
        project_id="p1",
        session_id="s_p1",
        session_memory_item_id=approved["memory_item_id"],
        proposed_category="technology-choice",
    )
    approved_promo = proj_svc.approve_promotion("p1", promo["promotion_id"])
    assert approved_promo["promotion"]["status"] == "approved"
    assert approved_promo["item"]["source_type"] == "session-promotion"

    # Architecture Decisions: accepted is immutable, supersession creates linked replacement
    adr1 = proj_svc.create_decision(
        project_id="p1",
        title="Backend Framework",
        context="Need async Python API",
        decision="Use FastAPI",
        status="accepted",
    )
    with pytest.raises(ImmutableDecisionError):
        proj_svc.update_decision("p1", adr1["decision_id"], decision="Use Flask instead")

    sup = proj_svc.supersede_decision(
        "p1",
        adr1["decision_id"],
        title="Backend Framework v2",
        decision="Use FastAPI with strict Pydantic v2 models",
    )
    assert sup["superseded"]["status"] == "superseded"
    assert sup["superseded"]["superseded_by"] == sup["replacement"]["decision_id"]


def test_staleness_conflicts_budget_archive_export_import(proj_svc: ProjectMemoryService) -> None:
    f_item = proj_svc.create_item(
        project_id="p1",
        scope_type="repository",
        workspace_id="ws1",
        repository_id="repo1",
        category="file-role",
        title="App entry",
        safe_summary="Backend entrypoint",
        structured_value={"relative_path": "src/app.py", "head_commit": "abc123"},
    )
    checks = proj_svc.check_staleness(
        "p1",
        current_head_commit="def456",
        existing_relative_paths=["src/other.py"],
    )
    assert checks[0]["new_state"] == "invalid-reference"
    assert proj_svc.get_item("p1", f_item["project_memory_id"])["staleness_state"] == "invalid-reference"

    # Budget cap: 20% project, 30% combined
    proj_svc.create_item(
        project_id="p1",
        category="security-rule",
        title="Loopback only",
        safe_summary="Bind 127.0.0.1 only.",
        context_eligibility="automatic",
    )
    preview = proj_svc.preview_context(
        project_id="p1",
        context_window_tokens=1000,
        user_memory_tokens_used=200,  # 300 combined cap - 200 user = 100 remaining (< 200 project cap)
        session_id="s_ctx",
        record_usage=True,
    )
    assert preview["budget_tokens"] == 100
    assert len(preview["selected"]) == 1
    assert len(proj_svc.list_use_records("p1", session_id="s_ctx")) == 1

    # Export and Import
    exp = proj_svc.export_project_memory("p1", export_format="json")
    assert exp["record"]["item_count"] >= 2

    foreign_import = json.dumps({
        "items": [
            {"project_id": "p_foreign", "category": "project-goal", "title": "Foreign", "safe_summary": "Bad"},
            {"category": "coding-convention", "title": "Lint", "safe_summary": "Use ruff."},
        ]
    })
    imp_prev = proj_svc.preview_import("p1", content=foreign_import)
    assert len(imp_prev["blocked"]) == 1
    assert len(imp_prev["accepted"]) == 1
    applied = proj_svc.apply_import("p1", content=foreign_import)
    assert applied["record"]["imported_count"] == 1

    # Archive project blocks new creations & disables automatic context
    proj_svc.archive_project("p1")
    with pytest.raises(OwnershipValidationError):
        proj_svc.create_item(
            project_id="p1",
            category="project-goal",
            title="After archive",
            safe_summary="Should fail",
        )


def test_project_memory_http_routes(db_path: Path) -> None:
    app = FastAPI()
    app.include_router(project_memory_router)
    app.state.project_memory_service = ProjectMemoryService(db_path)
    token = "step60-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))

    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/v1/projects/p1/memory/settings").status_code == 401

        r_create = client.post(
            "/api/v1/projects/p1/memory/items",
            headers=headers,
            json={
                "category": "project-goal",
                "title": "Local-first",
                "safe_summary": "Run completely offline.",
            },
        )
        assert r_create.status_code == 200
        assert r_create.json()["project_id"] == "p1"

        r_list = client.get("/api/v1/projects/p1/memory/items", headers=headers)
        assert r_list.status_code == 200
        assert r_list.json()["count"] == 1
