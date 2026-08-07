"""Migration-required policy tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import MigrationEngine, MigrationError, LATEST_VERSION


@pytest.mark.asyncio
async def test_reopening_current_db_does_not_fail(tmp_path):
    """Re-opening a current database succeeds."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    # Re-open with same dir
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    assert mgr2.status == "ready"


@pytest.mark.asyncio
async def test_auto_migrate_false_rejects_outdated(tmp_path):
    """With auto_apply=False, outdated DB raises migration required."""
    cfg = DatabaseConfig(data_dir=tmp_path, auto_apply_migrations=False)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Simulate outdated: delete the migration record
    from sovereign_backend.database.connection import open_connection
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version = 1")
        conn.execute("COMMIT")

    # Now re-initialize should fail with migration required
    mgr2 = DatabaseManager(cfg)
    with pytest.raises((ValueError, Exception)) as exc_info:
        await mgr2.initialize()
    assert "migration_required" in str(exc_info.value) or mgr2.status in ("migration-required", "unavailable")


@pytest.mark.asyncio
async def test_auto_migrate_true_applies_migrations(tmp_path):
    """With auto_apply=True, outdated DB is migrated on startup."""
    cfg = DatabaseConfig(data_dir=tmp_path, auto_apply_migrations=True)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Remove migration record to simulate outdated
    from sovereign_backend.database.connection import open_connection
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations")
        conn.execute("COMMIT")

    # Re-initialize with auto_apply=True
    cfg2 = DatabaseConfig(data_dir=tmp_path, auto_apply_migrations=True)
    mgr2 = DatabaseManager(cfg2)
    await mgr2.initialize()
    assert mgr2.status == "ready"
