"""
Step 58: Conversation and Session Memory — unit, adversarial, cross-session isolation,
sensitivity, compaction, context-budget, conflict, and export tests.
"""
from __future__ import annotations

import asyncio

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.memory import (
    DEFAULT_MEMORY_MODE,
    MemorySensitivityError,
    SessionMemoryService,
    scan_memory_text,
    validate_memory_type,
)


@pytest.fixture
def mem_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    svc = SessionMemoryService(cfg.db_path)
    return cfg, svc


def test_migration_v30_tables_and_no_vectors(mem_env):
    cfg, _ = mem_env
    assert LATEST_VERSION >= 30
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_session_memory_settings",
        "sovereign_session_memory_items",
        "sovereign_session_memory_item_revisions",
        "sovereign_session_memory_candidates",
        "sovereign_session_summaries",
        "sovereign_session_compactions",
        "sovereign_session_context_snapshots",
        "sovereign_session_memory_conflicts",
        "sovereign_session_memory_exports",
    }
    assert expected.issubset(names)
    # Confirm no vector, embedding, or long-term user memory tables exist
    assert not any("vector" in n or "embedding" in n or "long_term" in n for n in names)


def test_default_mode_and_external_extraction_blocked(mem_env):
    _, svc = mem_env
    defaults = svc.get_or_default_settings("sess_1", project_id="p1")
    assert defaults["memory_mode"] == DEFAULT_MEMORY_MODE == "history-only"

    with pytest.raises(PermissionError):
        svc.extract_candidates("sess_1", project_id="p1", messages=[{"role": "user", "message_id": "m1", "content": "Decision: Use SQLite"}])

    with pytest.raises(PermissionError):
        svc.update_settings(
            "sess_1",
            project_id="p1",
            memory_mode="structured-session-memory",
            external_extraction=True,
        )


def test_sensitivity_credential_private_path_and_hidden_reasoning_blocking():
    for bad_type in ("medical-profile", "credential", "password", "hidden-chain-of-thought", "provider-reasoning"):
        with pytest.raises(MemorySensitivityError):
            validate_memory_type(bad_type)

    _, r1 = scan_memory_text("api_key=sk-1234567890abcdef12345")
    assert "credential_like_content_blocked" in r1

    _, r2 = scan_memory_text("Saved at C:\\Users\\Alice\\secret.txt")
    assert "private_filesystem_path_blocked" in r2

    _, r3 = scan_memory_text("<think>secret chain of thought</think>")
    assert "hidden_reasoning_blocked" in r3


def test_cross_session_isolation_lifecycle_conflicts_and_context_assembly(mem_env):
    _, svc = mem_env
    svc.update_settings("sess_a", project_id="p1", memory_mode="structured-session-memory")
    svc.update_settings("sess_b", project_id="p1", memory_mode="structured-session-memory")

    cands_a = svc.extract_candidates(
        "sess_a",
        project_id="p1",
        messages=[
            {"role": "user", "message_id": "m1", "content": "Decision: Use local SQLite only\nConstraint: Max 512 tokens"},
            {"role": "user", "message_id": "m2", "content": "Decision: Use PostgreSQL"},
            {"role": "user", "message_id": "m3", "content": "Decision: leak api_key=sk-1234567890abcdef12345"},
        ],
    )
    # Credential line filtered out; 3 safe candidates remain
    assert len(cands_a) == 3

    # Approve first decision & constraint
    item_dec1 = svc.approve_candidate("sess_a", cands_a[0]["candidate_id"], expected_revision=1)
    item_con = svc.approve_candidate("sess_a", cands_a[1]["candidate_id"], expected_revision=1)
    assert item_dec1["verification_state"] == "user-verified"

    # Cross-session isolation: sess_b cannot see or read sess_a items
    assert svc.repo.list_items("sess_b") == []
    assert svc.repo.get_item("sess_b", item_dec1["memory_item_id"]) is None

    # Approving second decision triggers conflict detection
    item_dec2 = svc.approve_candidate("sess_a", cands_a[2]["candidate_id"], expected_revision=1)
    conflicts = svc.repo.list_conflicts("sess_a")
    assert len(conflicts) == 1
    assert conflicts[0]["resolution_state"] == "unresolved"

    # Unresolved conflicting items excluded from context; constraint included
    ctx1 = svc.preview_context("sess_a", current_user_message="What is our constraint?")
    selected_ids = {i["memory_item_id"] for i in ctx1["selected_memory_items"]}
    assert item_con["memory_item_id"] in selected_ids
    assert item_dec1["memory_item_id"] not in selected_ids

    # Resolve conflict, then delete constraint and verify exclusion
    svc.resolve_conflict("sess_a", conflicts[0]["conflict_id"], resolution_state="keep-newer", winning_item_id=item_dec2["memory_item_id"])
    svc.delete_item("sess_a", item_con["memory_item_id"], expected_revision=item_con["revision"])
    ctx2 = svc.preview_context("sess_a")
    assert all(i["memory_item_id"] != item_con["memory_item_id"] for i in ctx2["selected_memory_items"])

    # Compaction & summary revisioning keep original messages
    comp = svc.compact_session("sess_a", covered_message_start=0, covered_message_end=2, summary_text="Agreed on local DB.")
    assert comp["compaction"]["original_messages_kept"] is True
    assert comp["summary"]["summary_revision"] == 1

    # Export excludes deleted items
    exp = svc.export_memory("sess_a", export_format="markdown")
    assert "Max 512 tokens" not in exp["content"]
    assert "Agreed on local DB." in exp["content"]

    # Archived session blocks new extraction
    svc.update_settings("sess_a", project_id="p1", memory_mode="structured-session-memory", archived=True)
    with pytest.raises(PermissionError):
        svc.extract_candidates("sess_a", project_id="p1", messages=[{"role": "user", "message_id": "m4", "content": "Goal: new"}])
