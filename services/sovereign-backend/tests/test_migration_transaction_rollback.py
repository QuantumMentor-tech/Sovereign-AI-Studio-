"""
Migration transaction rollback tests — Step 29.
Verifies that a failed migration is rolled back atomically.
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
async def test_failed_migration_rolled_back(tmp_path):
    """Schema version is unchanged when a migration fails mid-way."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    # Record schema version before failed attempt
    from sovereign_backend.database.migrations import MigrationEngine
    engine = MigrationEngine(mgr._config.db_path)
    version_before = engine.get_state().schema_version

    import sovereign_backend.database.migration_runner as runner_mod
    import sovereign_backend.database.migration_preflight as preflight_mod
    original_runner = runner_mod.ALL_MIGRATIONS[:]
    original_preflight = preflight_mod.ALL_MIGRATIONS[:]

    class _FailingMigration:
        version = 5
        name = "migration-governance"
        checksum = "e" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "fails"
        def apply(self, conn):
            raise RuntimeError("rollback test")

    # Replace v5 with failing version
    runner_mod.ALL_MIGRATIONS = [m for m in original_runner if m.version != 5] + [_FailingMigration()]
    preflight_mod.ALL_MIGRATIONS = [m for m in original_preflight if m.version != 5] + [_FailingMigration()]
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(mgr._config.db_path, lock)
        with pytest.raises(MigrationRunnerError):
            await runner.apply_pending(auto_apply=True)

        # Schema version must be unchanged
        version_after = engine.get_state().schema_version
        assert version_after == version_before
    finally:
        runner_mod.ALL_MIGRATIONS = original_runner
        preflight_mod.ALL_MIGRATIONS = original_preflight


@pytest.mark.asyncio
async def test_failed_migration_no_migration_record_added(tmp_path):
    """No migration record is inserted when a migration fails (rollback)."""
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
        checksum = "0" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "fails after table creation"
        def apply(self, conn):
            # Use execute (not executescript) so the outer transaction controls commit/rollback
            conn.execute("CREATE TABLE IF NOT EXISTS _temp_partial2 (id INTEGER PRIMARY KEY)")
            raise RuntimeError("partial failure - no executescript")

    runner_mod.ALL_MIGRATIONS = [m for m in original_runner if m.version != 5] + [_FailingMigration()]
    preflight_mod.ALL_MIGRATIONS = [m for m in original_preflight if m.version != 5] + [_FailingMigration()]
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(mgr._config.db_path, lock)
        with pytest.raises(MigrationRunnerError):
            await runner.apply_pending(auto_apply=True)

        # v5 migration record must not exist (rollback succeeded)
        with open_connection(mgr._config.db_path) as conn:
            row = conn.execute(
                "SELECT version FROM sovereign_schema_migrations WHERE version=5"
            ).fetchone()
        assert row is None, "v5 migration record should have been rolled back"
    finally:
        runner_mod.ALL_MIGRATIONS = original_runner
        preflight_mod.ALL_MIGRATIONS = original_preflight


@pytest.mark.asyncio
async def test_second_migration_rollback_doesnt_affect_first(tmp_path):
    """When two migrations are pending and second fails, first is also rolled back."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(mgr._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=4")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    from sovereign_backend.database.migrations import MigrationEngine
    engine = MigrationEngine(mgr._config.db_path)
    version_before = engine.get_state().schema_version

    import sovereign_backend.database.migration_runner as runner_mod
    import sovereign_backend.database.migration_preflight as preflight_mod
    original_runner = runner_mod.ALL_MIGRATIONS[:]
    original_preflight = preflight_mod.ALL_MIGRATIONS[:]

    class _GoodMigration:
        version = 4
        name = "asset-registry"
        checksum = "g" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "good"
        def apply(self, conn):
            pass  # no-op

    class _FailingMigration:
        version = 5
        name = "migration-governance"
        checksum = "h" * 64
        risk_classification = "additive"
        requires_backup = False
        summary = "fails"
        def apply(self, conn):
            raise RuntimeError("second migration fails")

    runner_mod.ALL_MIGRATIONS = [m for m in original_runner if m.version not in (4, 5)] + [_GoodMigration(), _FailingMigration()]
    preflight_mod.ALL_MIGRATIONS = [m for m in original_preflight if m.version not in (4, 5)] + [_GoodMigration(), _FailingMigration()]
    try:
        lock = asyncio.Lock()
        runner = MigrationRunner(mgr._config.db_path, lock)
        with pytest.raises(MigrationRunnerError):
            await runner.apply_pending(auto_apply=True)

        # Both should be rolled back
        version_after = engine.get_state().schema_version
        assert version_after == version_before
    finally:
        runner_mod.ALL_MIGRATIONS = original_runner
        preflight_mod.ALL_MIGRATIONS = original_preflight
