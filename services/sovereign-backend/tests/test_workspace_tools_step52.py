"""
Step 52: Safe File and Workspace Tools — adversarial path, security, atomic write,
quarantine, rollback, and integration tests.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.workspace_tools import (
    BinaryFileError,
    PathConfinementError,
    RollbackConflictError,
    UnicodePathError,
    WorkspaceRootValidationError,
    WorkspaceToolsService,
    normalize_relative_path,
    resolve_confined_path,
)


@pytest.fixture
def ws_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    ws_dir = tmp_path / "sample_project"
    ws_dir.mkdir()
    (ws_dir / "README.md").write_text("# Sample\nHello world\n", encoding="utf-8")
    (ws_dir / "src").mkdir()
    (ws_dir / "src" / "app.py").write_text("def greet():\n    return 'hi'\n", encoding="utf-8")
    (ws_dir / ".env").write_text("API_KEY=secret\n", encoding="utf-8")
    (ws_dir / "image.bin").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x01\x02")

    svc = WorkspaceToolsService(cfg.db_path, sovereign_data_dir=data_dir)
    return cfg, data_dir, ws_dir, svc


def test_migration_v24_tables_exist(ws_env):
    cfg, *_ = ws_env
    assert LATEST_VERSION >= 24
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'sovereign_workspace_%'"
        ).fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_workspace_roots",
        "sovereign_workspace_change_proposals",
        "sovereign_workspace_change_proposal_items",
        "sovereign_workspace_change_operations",
        "sovereign_workspace_change_snapshots",
        "sovereign_workspace_quarantine_items",
        "sovereign_workspace_rollback_operations",
        "sovereign_workspace_tool_policy_versions",
    }
    assert expected.issubset(names)


def test_root_validation_blocks_broad_overlapping_and_appdata_roots(ws_env):
    _, data_dir, ws_dir, svc = ws_env

    # Home root blocked
    with pytest.raises(WorkspaceRootValidationError):
        svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="home", raw_path=str(Path.home()))

    # Sovereign data dir blocked
    with pytest.raises(WorkspaceRootValidationError):
        svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="data", raw_path=str(data_dir))

    # Valid root registers and hides private_canonical_path in sanitized output
    root = svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="sample", raw_path=str(ws_dir))
    sanitized = root.to_sanitized_dict()
    assert "private_canonical_path" not in sanitized
    assert sanitized["availability_state"] == "active"

    # Duplicate or overlapping child root blocked
    with pytest.raises(WorkspaceRootValidationError):
        svc.roots.register_root(project_id="p1", workspace_id="w2", safe_name="dup", raw_path=str(ws_dir))
    with pytest.raises(WorkspaceRootValidationError):
        svc.roots.register_root(project_id="p1", workspace_id="w2", safe_name="sub", raw_path=str(ws_dir / "src"))


def test_adversarial_path_traversal_and_unicode_blocked(ws_env):
    _, _, ws_dir, _ = ws_env
    bad_paths = [
        "../secret.txt",
        "%2e%2e/secret.txt",
        "src\\..\\..\\secret.txt",
        "C:\\Windows\\System32\\cmd.exe",
        "/etc/passwd",
        "\\\\server\\share\\file.txt",
        "file:///etc/passwd",
        "notes.txt:Zone.Identifier",
        "src/\x00evil.py",
    ]
    for bp in bad_paths:
        with pytest.raises((PathConfinementError, UnicodePathError)):
            resolve_confined_path(str(ws_dir), bp)

    for bad_name in ("CON", "NUL.txt", "COM1.log", "file. ", "file.", "a\u2215b.txt"):
        with pytest.raises((PathConfinementError, UnicodePathError)):
            normalize_relative_path(bad_name)


def test_protected_and_binary_files_blocked_from_read_and_search(ws_env):
    _, _, ws_dir, svc = ws_env
    root = svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="sample", raw_path=str(ws_dir))

    # Protected .env cannot be read
    with pytest.raises(PermissionError):
        svc.read_text(workspace_root_id=root.workspace_root_id, relative_path=".env")

    # Binary file cannot be read as text
    with pytest.raises(BinaryFileError):
        svc.read_text(workspace_root_id=root.workspace_root_id, relative_path="image.bin")

    # Search skips protected .env and finds src/app.py
    search = svc.search_text(workspace_root_id=root.workspace_root_id, query="greet")
    assert len(search["matches"]) == 1
    assert search["matches"][0]["relative_path"] == "src/app.py"

    # Stat marks protected and binary appropriately without absolute paths
    st_bin = svc.stat(workspace_root_id=root.workspace_root_id, relative_path="image.bin")
    assert st_bin["binary"] is True
    assert st_bin["readable_by_tool"] is False


def test_two_phase_proposal_diff_apply_conflict_and_rollback(ws_env):
    _, _, ws_dir, svc = ws_env
    root = svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="sample", raw_path=str(ws_dir))

    read_res = svc.read_text(workspace_root_id=root.workspace_root_id, relative_path="src/app.py")
    old_digest = read_res["revision_digest"]

    # Phase 1: Propose replacement (must not mutate disk)
    prop = svc.proposals.propose_replace_text(
        workspace_root_id=root.workspace_root_id,
        relative_path="src/app.py",
        new_content="def greet():\n    return 'hello sovereign'\n",
        expected_revision_digest=old_digest,
    )
    assert prop.state == "awaiting-approval"
    assert "hello sovereign" not in (ws_dir / "src" / "app.py").read_text(encoding="utf-8")

    # Approve and apply
    approved = svc.proposals.approve_proposal(prop.change_proposal_id, expected_revision=prop.revision)
    ops = svc.proposals.apply_proposal(
        proposal_id=approved.change_proposal_id,
        expected_revision=approved.revision,
        authorization_grant_id="grant_ws_1",
    )
    assert len(ops) == 1
    assert "hello sovereign" in (ws_dir / "src" / "app.py").read_text(encoding="utf-8")

    # Rollback restores original
    rb = svc.rollback_change(
        change_operation_id=ops[0].change_operation_id,
        authorization_grant_id="grant_rb_1",
    )
    assert rb.state == "completed"
    assert "return 'hi'" in (ws_dir / "src" / "app.py").read_text(encoding="utf-8")


def test_rollback_conflict_blocks_overwriting_newer_user_edits(ws_env):
    _, _, ws_dir, svc = ws_env
    root = svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="sample", raw_path=str(ws_dir))
    old_digest = svc.read_text(workspace_root_id=root.workspace_root_id, relative_path="README.md")["revision_digest"]

    prop = svc.proposals.propose_replace_text(
        workspace_root_id=root.workspace_root_id,
        relative_path="README.md",
        new_content="# Updated\n",
        expected_revision_digest=old_digest,
    )
    approved = svc.proposals.approve_proposal(prop.change_proposal_id, expected_revision=prop.revision)
    ops = svc.proposals.apply_proposal(
        proposal_id=approved.change_proposal_id,
        expected_revision=approved.revision,
        authorization_grant_id="grant_ws_2",
    )

    # Simulate user editing README.md after apply
    (ws_dir / "README.md").write_text("# User manual edit\n", encoding="utf-8")
    with pytest.raises(RollbackConflictError):
        svc.rollback_change(
            change_operation_id=ops[0].change_operation_id,
            authorization_grant_id="grant_rb_2",
        )


def test_patch_proposal_quarantine_and_restore(ws_env):
    _, _, ws_dir, svc = ws_env
    root = svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="sample", raw_path=str(ws_dir))

    patch = (
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1,2 +1,2 @@\n"
        " # Sample\n"
        "-Hello world\n"
        "+Hello patched world\n"
    )
    p_prop = svc.proposals.propose_apply_patch(
        workspace_root_id=root.workspace_root_id,
        patch_text=patch,
    )
    p_app = svc.proposals.approve_proposal(p_prop.change_proposal_id, expected_revision=p_prop.revision)
    svc.proposals.apply_proposal(
        proposal_id=p_app.change_proposal_id,
        expected_revision=p_app.revision,
        authorization_grant_id="grant_patch_1",
    )
    assert "Hello patched world" in (ws_dir / "README.md").read_text(encoding="utf-8")

    # Quarantine README.md and restore it
    q_prop = svc.proposals.propose_simple_fs_op(
        workspace_root_id=root.workspace_root_id,
        operation_kind="quarantine",
        relative_path="README.md",
    )
    q_app = svc.proposals.approve_proposal(q_prop.change_proposal_id, expected_revision=q_prop.revision)
    svc.proposals.apply_proposal(
        proposal_id=q_app.change_proposal_id,
        expected_revision=q_app.revision,
        authorization_grant_id="grant_q_1",
    )
    assert not (ws_dir / "README.md").exists()

    q_items = svc.repo.list_quarantine_items(workspace_root_id=root.workspace_root_id)
    assert len(q_items) == 1
    restored = svc.restore_quarantined(
        quarantine_id=q_items[0].quarantine_id,
        workspace_root_id=root.workspace_root_id,
    )
    assert restored.state == "restored"
    assert (ws_dir / "README.md").exists()
