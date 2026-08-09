"""
Migration maintenance mode tests — Step 29.
Verifies database manager behaves correctly during migration states.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_manager_status_ready_after_bootstrap(ready_db):
    """Manager status is 'ready' after clean bootstrap."""
    assert ready_db.status == "ready"


@pytest.mark.asyncio
async def test_manager_schema_version_correct_after_bootstrap(ready_db):
    """Manager reports correct schema version after bootstrap."""
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert ready_db.schema_version == LATEST_VERSION


@pytest.mark.asyncio
async def test_manager_get_migration_planner(ready_db):
    """get_migration_planner returns a functional MigrationPlanner."""
    planner = ready_db.get_migration_planner()
    plan = planner.build_plan()
    assert plan.plan_state == "current"


@pytest.mark.asyncio
async def test_manager_init_fails_on_future_schema(tmp_path):
    """Manager initialize raises when DB has a future schema version."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Inject a future migration record
    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (9999, 'future', 'fff', '2099-01-01T00:00:00+00:00', '99.0.0')"
        )
        conn.execute("COMMIT")

    cfg2 = DatabaseConfig(data_dir=tmp_path)
    mgr2 = DatabaseManager(cfg2)
    with pytest.raises(ValueError) as exc_info:
        await mgr2.initialize()
    assert "schema_too_new" in str(exc_info.value) or "too_new" in str(exc_info.value)


@pytest.mark.asyncio
async def test_manager_init_fails_on_checksum_mismatch(tmp_path):
    """Manager initialize raises when a migration checksum is tampered."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "UPDATE sovereign_schema_migrations SET checksum='tampered' WHERE version=1"
        )
        conn.execute("COMMIT")

    cfg2 = DatabaseConfig(data_dir=tmp_path)
    mgr2 = DatabaseManager(cfg2)
    with pytest.raises(ValueError) as exc_info:
        await mgr2.initialize()
    assert "checksum" in str(exc_info.value)


@pytest.mark.asyncio
async def test_manager_journal_mode_is_wal(ready_db):
    """Database journal mode is WAL after initialization."""
    assert ready_db.journal_mode == "wal"


@pytest.mark.asyncio
async def test_manager_error_code_none_when_ready(ready_db):
    """error_code is None when database is ready."""
    assert ready_db.error_code is None
