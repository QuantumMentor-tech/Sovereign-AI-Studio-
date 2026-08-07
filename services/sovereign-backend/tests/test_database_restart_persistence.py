"""Database restart persistence tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.mark.asyncio
async def test_database_id_stable_across_restart(tmp_path):
    """Database ID remains stable after restart."""
    cfg = DatabaseConfig(data_dir=tmp_path)

    # First start
    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()
    db_id_1 = mgr1.get_metadata("database_id")
    schema_v1 = mgr1.schema_version
    assert mgr1.status == "ready"

    # Second start (same directory = same database)
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    db_id_2 = mgr2.get_metadata("database_id")
    schema_v2 = mgr2.schema_version

    assert db_id_1 == db_id_2, "Database ID must be stable across restarts"
    assert schema_v1 == schema_v2, "Schema version must not change on restart"
    assert mgr2.status == "ready"


@pytest.mark.asyncio
async def test_migration_not_reapplied_on_restart(tmp_path):
    """Migration is not applied again when schema is current."""
    cfg = DatabaseConfig(data_dir=tmp_path)

    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(cfg.db_path) as conn:
        count_before = conn.execute("SELECT COUNT(*) FROM sovereign_schema_migrations").fetchone()[0]

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()

    with open_connection(cfg.db_path) as conn:
        count_after = conn.execute("SELECT COUNT(*) FROM sovereign_schema_migrations").fetchone()[0]

    assert count_before == count_after, "Migration must not be duplicated on restart"


@pytest.mark.asyncio
async def test_wal_mode_preserved_after_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    assert mgr.journal_mode == "wal"

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    assert mgr2.journal_mode == "wal"


@pytest.mark.asyncio
async def test_no_job_rows_exist(tmp_path):
    """Jobs are memory-only — no job tables in initial schema."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    from sovereign_backend.database.connection import open_connection
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%job%'"
        ).fetchall()
    assert not rows, "No job tables should exist"
