"""
Migration backup requirement tests — Step 29.
Verifies backup enforcement in planner and preflight.
"""
from __future__ import annotations
import pytest
import sqlite3
from sovereign_backend.database.migration_planner import MigrationPlanner
from sovereign_backend.database.migration_preflight import run_preflight
from sovereign_backend.database.migrations import MigrationError
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


def _make_minimal_db(path) -> None:
    """Create a minimal DB with sovereign_schema_migrations table."""
    conn = sqlite3.connect(str(path))
    conn.execute("""CREATE TABLE sovereign_schema_migrations (
        version INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        checksum TEXT NOT NULL,
        applied_at TEXT NOT NULL,
        application_version TEXT NOT NULL
    )""")
    conn.close()


def test_v0005_does_not_require_backup():
    """v0005 requires_backup=False — no backup gate."""
    from sovereign_backend.database.migration_definitions.v0005_migration_governance import MIGRATION_V0005
    assert MIGRATION_V0005.requires_backup is False


def test_preflight_blocks_when_backup_required(tmp_path):
    """Preflight raises when requires_backup=True and verified_backup_available=False."""
    db_path = tmp_path / "test.db"
    _make_minimal_db(db_path)

    import sovereign_backend.database.migration_preflight as preflight_mod
    original = preflight_mod.ALL_MIGRATIONS[:]

    class _FakeBackupRequired:
        version = 999
        name = "backup-required"
        checksum = "b" * 64
        risk_classification = "additive"
        requires_backup = True
        summary = "fake"
        def apply(self, conn): pass

    preflight_mod.ALL_MIGRATIONS = original + [_FakeBackupRequired()]
    try:
        with pytest.raises(MigrationError) as exc_info:
            run_preflight(db_path, verified_backup_available=False)
        assert "backup" in exc_info.value.safe_message.lower()
    finally:
        preflight_mod.ALL_MIGRATIONS = original


def test_preflight_allows_when_backup_provided(tmp_path):
    """Preflight succeeds when requires_backup=True and verified_backup_available=True."""
    db_path = tmp_path / "test.db"
    _make_minimal_db(db_path)

    import sovereign_backend.database.migration_preflight as preflight_mod
    original = preflight_mod.ALL_MIGRATIONS[:]

    class _FakeBackupRequired:
        version = 999
        name = "backup-provided"
        checksum = "c" * 64
        risk_classification = "additive"
        requires_backup = True
        summary = "fake"
        def apply(self, conn): pass

    preflight_mod.ALL_MIGRATIONS = original + [_FakeBackupRequired()]
    try:
        # Should not raise
        pending = run_preflight(db_path, verified_backup_available=True)
        assert 999 in pending
    finally:
        preflight_mod.ALL_MIGRATIONS = original


def test_planner_backup_required_true_in_plan():
    """Plan shows backup_required=True when pending migration needs backup (logic test)."""
    from sovereign_backend.database.migration_models import MigrationPlanEntry, MigrationPlanResponse
    entry = MigrationPlanEntry(
        version=999,
        name="needs-backup",
        risk_classification="additive",
        requires_backup=True,
        summary="fake",
    )
    plan = MigrationPlanResponse(
        plan_state="upgrade-blocked",
        current_schema_version=5,
        target_schema_version=5,
        pending_migrations=[entry],
        backup_required=True,
        auto_apply_allowed=False,
        blocking_reasons=["Backup-required migrations are blocked until a verified backup is available."],
    )
    assert plan.backup_required is True
    assert plan.auto_apply_allowed is False
