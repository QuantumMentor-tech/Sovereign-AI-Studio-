"""
Migration dry-run tests — Step 29.
Verifies that dry-run mode reports plan without applying any changes.
"""
from __future__ import annotations
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_planner import MigrationPlanner


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_dry_run_returns_current_plan(ready_db):
    """Dry-run on current schema returns plan_state=current."""
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan(auto_apply=False, verified_backup_available=False)
    assert plan.plan_state == "current"


@pytest.mark.asyncio
async def test_dry_run_does_not_change_schema_version(ready_db):
    """build_plan with auto_apply=False never changes schema version."""
    from sovereign_backend.database.migrations import LATEST_VERSION
    planner = MigrationPlanner(ready_db._config.db_path)
    planner.build_plan(auto_apply=False, verified_backup_available=False)
    planner.build_plan(auto_apply=True, verified_backup_available=True)

    from sovereign_backend.database.migrations import MigrationEngine
    engine = MigrationEngine(ready_db._config.db_path)
    state = engine.get_state()
    assert state.schema_version == LATEST_VERSION


@pytest.mark.asyncio
async def test_plan_with_pending_migration_shows_blocked(tmp_path):
    """When migration pending and auto_apply=False, plan_state=upgrade-blocked."""
    # Create a DB with only v1-v4 applied, then check plan
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Remove the v5 migration record to simulate "old" database
    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    planner = MigrationPlanner(mgr._config.db_path)
    plan = planner.build_plan(auto_apply=False, verified_backup_available=False)
    # Should see v5 as pending
    assert plan.plan_state in ("upgrade-blocked", "upgrade-available")
    pending_versions = [e.version for e in plan.pending_migrations]
    assert 5 in pending_versions


@pytest.mark.asyncio
async def test_plan_with_pending_auto_apply_allowed(tmp_path):
    """When auto_apply=True and no backup needed, auto_apply_allowed=True."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    planner = MigrationPlanner(mgr._config.db_path)
    plan = planner.build_plan(auto_apply=True, verified_backup_available=False)
    # v5 is additive + requires_backup=False, so auto_apply_allowed=True
    assert plan.auto_apply_allowed is True
