"""
Migration concurrency tests — Step 29.
Verifies that concurrent migration attempts are blocked by the process-level lock.
"""
from __future__ import annotations
import asyncio
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_runner import MigrationRunner, MigrationRunnerError, _MIGRATION_LOCK


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_concurrent_migration_blocked(ready_db):
    """Second concurrent migration attempt raises migration_in_progress."""
    # Acquire the process-level lock to simulate an in-progress migration
    acquired = _MIGRATION_LOCK.acquire(blocking=False)
    assert acquired, "Test precondition: lock must be acquirable"
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(ready_db._config.db_path, lock)
        with pytest.raises(MigrationRunnerError) as exc_info:
            await runner.apply_pending(auto_apply=True)
        assert exc_info.value.code == "database_migration_in_progress"
    finally:
        _MIGRATION_LOCK.release()


@pytest.mark.asyncio
async def test_migration_lock_released_after_success(ready_db):
    """Process lock is released after a successful (no-op) migration."""
    lock = asyncio.Lock()
    runner = MigrationRunner(ready_db._config.db_path, lock)
    await runner.apply_pending(auto_apply=True)
    # Lock should be releasable now
    acquired = _MIGRATION_LOCK.acquire(blocking=False)
    assert acquired, "Lock should be free after successful migration"
    _MIGRATION_LOCK.release()


@pytest.mark.asyncio
async def test_migration_lock_released_after_failure(tmp_path):
    """Process lock is released even when migration fails."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    import sovereign_backend.database.migration_runner as runner_mod
    import sovereign_backend.database.migration_preflight as preflight_mod
    original_runner = runner_mod.ALL_MIGRATIONS[:]
    original_preflight = preflight_mod.ALL_MIGRATIONS[:]

    class _FailingMigration:
        version = 5
        name = "migration-governance"
        checksum = "i" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "fails"
        def apply(self, conn):
            raise RuntimeError("lock release test")

    runner_mod.ALL_MIGRATIONS = [m for m in original_runner if m.version != 5] + [_FailingMigration()]
    preflight_mod.ALL_MIGRATIONS = [m for m in original_preflight if m.version != 5] + [_FailingMigration()]
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(mgr._config.db_path, lock)
        with pytest.raises(MigrationRunnerError):
            await runner.apply_pending(auto_apply=True)

        # Lock must be released
        acquired = _MIGRATION_LOCK.acquire(blocking=False)
        assert acquired, "Lock should be free after failed migration"
        _MIGRATION_LOCK.release()
    finally:
        runner_mod.ALL_MIGRATIONS = original_runner
        preflight_mod.ALL_MIGRATIONS = original_preflight
