"""
Migration planner tests — Step 29.
Verifies read-only plan building logic.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_planner import MigrationPlanner
from sovereign_backend.database.migration_models import MigrationPlanResponse, SchemaStatusResponse


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_plan_state_current_when_schema_is_latest(ready_db):
    """build_plan returns plan_state='current' when all migrations are applied."""
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.plan_state == "current"


@pytest.mark.asyncio
async def test_plan_no_pending_when_current(ready_db):
    """No pending migrations when schema is current."""
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.pending_migrations == []


@pytest.mark.asyncio
async def test_plan_backup_required_false_for_current(ready_db):
    """backup_required is False when all migrations are applied."""
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.backup_required is False


@pytest.mark.asyncio
async def test_schema_status_fields_present(ready_db):
    """build_schema_status returns all required fields."""
    planner = MigrationPlanner(ready_db._config.db_path)
    status = planner.build_schema_status()
    assert isinstance(status, SchemaStatusResponse)
    assert status.current_schema_version >= 0
    assert status.latest_supported_schema_version >= status.current_schema_version
    assert status.minimum_supported_schema_version >= 1
    assert status.migration_status in ("current", "migration-required", "incompatible", "checksum-mismatch")
    assert len(status.schema_fingerprint_short) > 0


@pytest.mark.asyncio
async def test_schema_status_compatible_after_bootstrap(ready_db):
    """schema_compatible is True after clean bootstrap."""
    planner = MigrationPlanner(ready_db._config.db_path)
    status = planner.build_schema_status()
    assert status.schema_compatible is True


@pytest.mark.asyncio
async def test_plan_incompatible_for_future_schema(ready_db):
    """plan_state=incompatible when DB has a future schema version."""
    from sovereign_backend.database.connection import open_connection
    # Inject a fake future migration record
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (999, 'future-migration', 'aaa', '2099-01-01T00:00:00+00:00', '99.0.0')"
        )
        conn.execute("COMMIT")
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.plan_state == "incompatible"


@pytest.mark.asyncio
async def test_plan_invalid_on_checksum_mismatch(ready_db):
    """plan_state=invalid when a stored checksum doesn't match known definition."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "UPDATE sovereign_schema_migrations SET checksum='tampered' WHERE version=1"
        )
        conn.execute("COMMIT")
    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.plan_state == "invalid"


@pytest.mark.asyncio
async def test_planner_is_readonly(ready_db):
    """MigrationPlanner never writes — schema version unchanged after build_plan."""
    from sovereign_backend.database.migrations import MigrationEngine
    engine = MigrationEngine(ready_db._config.db_path)
    before = engine.get_state().schema_version
    planner = MigrationPlanner(ready_db._config.db_path)
    planner.build_plan()
    planner.build_schema_status()
    after = engine.get_state().schema_version
    assert before == after
