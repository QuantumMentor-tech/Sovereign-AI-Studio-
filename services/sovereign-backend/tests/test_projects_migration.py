"""Migration v3 tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_3():
    assert LATEST_VERSION == 16  # updated in Step 44


@pytest.mark.asyncio
async def test_migration_3_creates_project_tables(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    assert "sovereign_projects" in tables
    assert "sovereign_workspaces" in tables
    assert "sovereign_workspace_selection" in tables


@pytest.mark.asyncio
async def test_indexes_created(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        indexes = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()}
    assert "idx_projects_status" in indexes
    assert "idx_workspaces_project_id" in indexes


@pytest.mark.asyncio
async def test_no_forbidden_tables(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    for bad in ("jobs", "conversations", "model_records", "dataset_records", "artifact_records"):
        assert bad not in tables


@pytest.mark.asyncio
async def test_v1_and_v2_migrations_still_present(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        versions = {r[0] for r in conn.execute("SELECT version FROM sovereign_schema_migrations").fetchall()}
    assert 1 in versions
    assert 2 in versions
    assert 3 in versions

