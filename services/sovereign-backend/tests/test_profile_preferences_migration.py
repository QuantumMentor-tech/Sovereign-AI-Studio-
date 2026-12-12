"""Migration v2 tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_2():
    from sovereign_backend.database.migrations import LATEST_VERSION
    # Step 27 adds v3 — latest is now 3
    assert LATEST_VERSION == 25  # updated in Step 53


@pytest.mark.asyncio
async def test_migration_2_applied_on_fresh_bootstrap(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert mgr.schema_version == LATEST_VERSION


@pytest.mark.asyncio
async def test_both_tables_created(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    assert "sovereign_user_profile" in tables
    assert "sovereign_user_preferences" in tables


@pytest.mark.asyncio
async def test_migration_2_checksum_valid(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    from sovereign_backend.database.migration_definitions.v0002_user_profile_preferences import MIGRATION_V0002
    with open_connection(cfg.db_path) as conn:
        row = conn.execute(
            "SELECT checksum FROM sovereign_schema_migrations WHERE version=2"
        ).fetchone()
    assert row is not None
    assert row["checksum"] == MIGRATION_V0002.checksum


@pytest.mark.asyncio
async def test_no_job_or_project_tables(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    for bad in ("jobs", "projects", "workspaces", "conversations", "users"):
        assert bad not in tables


@pytest.mark.asyncio
async def test_v1_migration_row_preserved(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        row = conn.execute("SELECT version FROM sovereign_schema_migrations WHERE version=1").fetchone()
    assert row is not None

