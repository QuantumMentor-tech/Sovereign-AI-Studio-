"""
Comprehensive tests for Phase 10, Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

import asyncio
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.api.routes.long_term_memory import long_term_memory_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.memory import SessionMemoryService
from sovereign_backend.memory.long_term import (
    HARD_MAX_BUDGET_RATIO,
    LongTermMemorySensitivityError,
    LongTermMemoryService,
    ProhibitedCategoryError,
    PromotionEligibilityError,
)


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    data_dir = tmp_path / "app_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(cfg).initialize())
    return cfg.db_path


@pytest.fixture()
def ltm_svc(db_path: Path) -> LongTermMemoryService:
    return LongTermMemoryService(db_path)


@pytest.fixture()
def sess_svc(db_path: Path) -> SessionMemoryService:
    return SessionMemoryService(db_path)


def test_migration_v31_tables_and_isolation(db_path: Path) -> None:
    assert LATEST_VERSION >= 31
    assert len(ALL_MIGRATIONS) >= 31
    with open_connection(db_path) as conn:
        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    expected = {
        "sovereign_long_term_memory_settings",
        "sovereign_long_term_memory_items",
        "sovereign_long_term_memory_item_revisions",
        "sovereign_long_term_memory_sources",
        "sovereign_long_term_memory_promotions",
        "sovereign_long_term_memory_conflicts",
        "sovereign_long_term_memory_use_records",
        "sovereign_long_term_memory_exports",
        "sovereign_long_term_memory_imports",
        "sovereign_long_term_memory_policy_versions",
    }
    assert expected.issubset(tables)
    assert "sovereign_user_profile" in tables
    assert "sovereign_user_preferences" in tables


def test_prohibited_categories_and_credentials_blocked(ltm_svc: LongTermMemoryService) -> None:
    for cat in ("password", "api-key", "private-key", "hidden-chain-of-thought", "medical-profile"):
        with pytest.raises(ProhibitedCategoryError):
            ltm_svc.create_item(
                user_profile_id="u1",
                category=cat,
                title="Blocked",
                statement="Should never be saved",
            )

    with pytest.raises(LongTermMemorySensitivityError):
        ltm_svc.create_item(
            user_profile_id="u1",
            category="personal-note",
            title="Key",
            statement="api_key=sk-1234567890abcdef1234567890",
        )

    with pytest.raises(LongTermMemorySensitivityError):
        ltm_svc.create_item(
            user_profile_id="u1",
            category="personal-note",
            title="Recovery",
            statement="recovery_code=ABCD-1234-EFGH",
        )

    with pytest.raises(LongTermMemorySensitivityError):
        ltm_svc.create_item(
            user_profile_id="u1",
            category="personal-note",
            title="Restricted auto",
            statement="Private note",
            sensitivity_category="restricted",
            context_eligibility="automatic",
        )


def test_sensitivity_defaults_and_revision_lifecycle(ltm_svc: LongTermMemoryService) -> None:
    personal = ltm_svc.create_item(
        user_profile_id="u1",
        category="personal-note",
        title="Timezone",
        statement="Prefer UTC timestamps in reports.",
        sensitivity_category="personal",
        priority=4,
    )
    assert personal["context_eligibility"] == "manual-only"
    assert personal["revision"] == 1

    updated = ltm_svc.update_item(
        personal["long_term_memory_id"],
        expected_revision=1,
        statement="Prefer ISO-8601 UTC timestamps in all reports.",
    )
    assert updated["revision"] == 2
    assert len(ltm_svc.list_revisions(personal["long_term_memory_id"])) == 2

    with pytest.raises(ValueError, match="Revision conflict"):
        ltm_svc.update_item(
            personal["long_term_memory_id"],
            expected_revision=1,
            statement="Stale write",
        )

    archived = ltm_svc.archive_item(personal["long_term_memory_id"], expected_revision=2)
    assert archived["status"] == "archived"
    restored = ltm_svc.restore_item(personal["long_term_memory_id"], expected_revision=3)
    assert restored["status"] == "active"


def test_session_promotion_eligibility(
    ltm_svc: LongTermMemoryService,
    sess_svc: SessionMemoryService,
) -> None:
    sess_svc.update_settings(
        "s1",
        project_id="p1",
        memory_mode="structured-session-memory",
    )
    cands = sess_svc.extract_candidates(
        "s1",
        project_id="p1",
        messages=[
            {
                "message_id": "m1",
                "role": "user",
                "content": "Goal: keep responses concise with bullet points.",
            }
        ],
    )
    assert len(cands) >= 1
    cand = cands[0]

    # Candidate is not an approved item yet -> rejected
    with pytest.raises(PromotionEligibilityError):
        ltm_svc.promote_from_session(
            user_profile_id="u1",
            session_id="s1",
            session_memory_item_id="missing_item",
            category="communication-preference",
        )

    approved = sess_svc.approve_candidate(
        "s1",
        cand["candidate_id"],
        expected_revision=cand["revision"],
    )
    res = ltm_svc.promote_from_session(
        user_profile_id="u1",
        session_id="s1",
        session_memory_item_id=approved["memory_item_id"],
        category="communication-preference",
        priority=5,
    )
    assert res["promotion"]["status"] == "approved"
    assert res["item"] is not None
    assert res["item"]["source_type"] == "session-promotion"
    sources = ltm_svc.list_sources(res["item"]["long_term_memory_id"])
    assert sources[0]["source_session_id"] == "s1"


def test_conflict_detection_resolution_and_budget_selection(ltm_svc: LongTermMemoryService) -> None:
    ltm_svc.update_settings("u1", automatic_context_use=True, default_budget_ratio=0.15)
    a = ltm_svc.create_item(
        user_profile_id="u1",
        category="output-format-preference",
        title="Code style",
        statement="Use 2-space indentation for TypeScript.",
        priority=5,
    )
    b = ltm_svc.create_item(
        user_profile_id="u1",
        category="output-format-preference",
        title="Code style",
        statement="Use 4-space indentation for TypeScript.",
        priority=4,
    )
    conflicts = ltm_svc.list_conflicts("u1", resolution_state="open")
    assert len(conflicts) == 1

    # While open conflict exists, both conflicting items are excluded from context
    plan_during = ltm_svc.select_context(
        user_profile_id="u1",
        session_id="s_ctx",
        context_window_tokens=1000,
        record_usage=False,
    )
    assert plan_during["selected"] == []
    assert plan_during["budget_tokens"] == 150

    # Resolve conflict keeping b
    resolved = ltm_svc.resolve_conflict(
        conflicts[0]["conflict_id"],
        resolution_state="resolved-keep-b",
        resolution_note="Prefer 4 spaces",
    )
    assert resolved["winning_memory_id"] == b["long_term_memory_id"]
    assert ltm_svc.get_item(a["long_term_memory_id"])["status"] == "superseded"

    # Hard max budget cap 25% even if caller asks for 0.90
    plan_after = ltm_svc.select_context(
        user_profile_id="u1",
        session_id="s_ctx",
        context_window_tokens=1000,
        budget_ratio=0.90,
        record_usage=True,
    )
    assert plan_after["budget_ratio"] == HARD_MAX_BUDGET_RATIO
    assert plan_after["budget_tokens"] == 250
    assert len(plan_after["selected"]) == 1
    assert plan_after["selected"][0]["long_term_memory_id"] == b["long_term_memory_id"]
    assert len(ltm_svc.list_use_records(session_id="s_ctx")) == 1


def test_expiration_export_import_and_delete_all(ltm_svc: LongTermMemoryService) -> None:
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    ltm_svc.create_item(
        user_profile_id="u1",
        category="workflow-preference",
        title="Temp rule",
        statement="Temporary preference",
        expiration_policy="custom",
        custom_expires_at=past,
    )
    ltm_svc.create_item(
        user_profile_id="u1",
        category="workflow-preference",
        title="Permanent rule",
        statement="Always write unit tests.",
    )
    items = ltm_svc.list_items("u1", status="active")
    assert len(items) == 1
    assert items[0]["title"] == "Permanent rule"

    exp_json = ltm_svc.export_memories("u1", export_format="json")
    assert exp_json["record"]["item_count"] >= 1
    exp_md = ltm_svc.export_memories("u1", export_format="markdown")
    assert "Permanent rule" in exp_md["content"]

    import_payload = json.dumps({
        "items": [
            {
                "category": "workflow-preference",
                "title": "Permanent rule",
                "statement": "Always write unit tests.",
            },
            {
                "category": "password",
                "title": "Bad",
                "statement": "secret",
            },
            {
                "category": "tool-preference",
                "title": "Formatter",
                "statement": "Use ruff for Python formatting.",
            },
        ]
    })
    preview = ltm_svc.preview_import("u1", content=import_payload)
    assert len(preview["accepted"]) == 1
    assert len(preview["skipped"]) == 1
    assert len(preview["blocked"]) == 1

    committed = ltm_svc.commit_import("u1", content=import_payload)
    assert committed["record"]["imported_count"] == 1

    deleted = ltm_svc.delete_all("u1")
    assert deleted["deleted_count"] >= 2
    assert ltm_svc.list_items("u1", include_deleted=True) == []


def test_long_term_memory_http_routes(db_path: Path) -> None:
    app = FastAPI()
    app.include_router(long_term_memory_router)
    app.state.long_term_memory_service = LongTermMemoryService(db_path)
    token = "step59-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))
    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {token}"}

        # Unauthenticated rejected
        assert client.get("/api/v1/memory/long-term/settings").status_code == 401

        r_create = client.post(
            "/api/v1/memory/long-term/items",
            headers=headers,
            json={
                "user_profile_id": "u_api",
                "category": "model-preference",
                "title": "Local default",
                "statement": "Prefer Qwen 2.5 Coder for code edits.",
                "priority": 5,
            },
        )
        assert r_create.status_code == 200
        item_id = r_create.json()["long_term_memory_id"]

        r_list = client.get("/api/v1/memory/long-term/items?user_profile_id=u_api", headers=headers)
        assert r_list.status_code == 200
        assert r_list.json()["count"] == 1

        r_bad = client.post(
            "/api/v1/memory/long-term/items",
            headers=headers,
            json={
                "user_profile_id": "u_api",
                "category": "api-key",
                "title": "Secret",
                "statement": "sk-1234567890abcdef1234567890",
            },
        )
        assert r_bad.status_code == 403

        r_del_all = client.post(
            "/api/v1/memory/long-term/delete-all",
            headers=headers,
            json={"user_profile_id": "u_api", "confirm_phrase": "DELETE_ALL_LONG_TERM_MEMORY"},
        )
        assert r_del_all.status_code == 200
        assert r_del_all.json()["deleted_count"] == 1
        assert item_id
