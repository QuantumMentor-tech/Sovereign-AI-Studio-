"""
Migration execution failure tests — Step 29.
Verifies that migration failures are recorded and surfaced correctly.
"""
from __future__ import annotations
import asyncio
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_runner import MigrationRunner, MigrationRunnerError


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_runner_returns_zero_when_no_pending(ready_db):
    """MigrationRunner returns 0 when no migrations are pending."""
    lock = asyncio.Lock()
    runner = MigrationRunner(ready_db._config.db_path, lock)
    applied = await runner.apply_pending(auto_apply=True)
    assert applied == 0


@pytest.mark.asyncio
async def test_runner_raises_when_auto_apply_false_and_pending(tmp_path):
    """MigrationRunner raises MigrationRunnerError when auto_apply=False and pending exist."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Remove v5 to create a pending migration
    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    lock = asyncio.Lock()
    runner = MigrationRunner(mgr._config.db_path, lock)
    with pytest.raises(MigrationRunnerError) as exc_info:
        await runner.apply_pending(auto_apply=False)
    assert exc_info.value.code == "database_migration_required"


@pytest.mark.asyncio
async def test_runner_applies_pending_migration(tmp_path):
    """MigrationRunner applies a pending migration and returns count."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    lock = asyncio.Lock()
    runner = MigrationRunner(mgr._config.db_path, lock)
    applied = await runner.apply_pending(auto_apply=True)
    assert applied == 1


@pytest.mark.asyncio
async def test_runner_schema_state_updated_after_apply(tmp_path):
    """Schema state is updated to 'current' after successful migration."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    lock = asyncio.Lock()
    runner = MigrationRunner(mgr._config.db_path, lock)
    await runner.apply_pending(auto_apply=True)

    from sovereign_backend.database.schema_state import SchemaStateManager
    state_mgr = SchemaStateManager(mgr._config.db_path)
    state = state_mgr.get_state()
    assert state["migration_status"] == "current"


@pytest.mark.asyncio
async def test_runner_failure_recorded_in_history(tmp_path):
    """Failed migration is recorded with status='failed' in history."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=6")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=7")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=8")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=11")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=12")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=13")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=14")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=15")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=16")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=17")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=18")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=19")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=20")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=21")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=22")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=23")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=24")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=25")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=26")
        conn.execute("COMMIT")

    # Inject a bad migration that will fail
    import sovereign_backend.database.migration_runner as runner_mod
    import sovereign_backend.database.migration_preflight as preflight_mod
    original_runner = runner_mod.ALL_MIGRATIONS[:]
    original_preflight = preflight_mod.ALL_MIGRATIONS[:]

    class _BadMigration:
        version = 27
        name = "bad-migration"
        checksum = "f" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "intentionally broken"
        def apply(self, conn):
            raise RuntimeError("intentional failure for test")

    runner_mod.ALL_MIGRATIONS = original_runner + [_BadMigration()]
    preflight_mod.ALL_MIGRATIONS = original_preflight + [_BadMigration()]
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(mgr._config.db_path, lock)
        with pytest.raises(MigrationRunnerError) as exc_info:
            await runner.apply_pending(auto_apply=True)
        assert exc_info.value.code == "database_migration_failed"

        # Check history has a failed record
        from sovereign_backend.database.migration_history import MigrationHistoryManager
        hist = MigrationHistoryManager(mgr._config.db_path)
        runs = hist.get_recent_runs()
        failed_runs = [r for r in runs if r["status"] == "failed"]
        assert len(failed_runs) >= 1
    finally:
        runner_mod.ALL_MIGRATIONS = original_runner
        preflight_mod.ALL_MIGRATIONS = original_preflight
