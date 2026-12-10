"""Migration v4 tests — Step 28."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_4():
    assert LATEST_VERSION == 14  # updated in Step 42


@pytest.mark.asyncio
async def test_migration_4_creates_registry_tables(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    assert "sovereign_models" in tables
    assert "sovereign_datasets" in tables
    assert "sovereign_artifacts" in tables


@pytest.mark.asyncio
async def test_registry_indexes_created(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        indexes = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()}
    assert "idx_models_project_id" in indexes
    assert "idx_datasets_project_id" in indexes
    assert "idx_artifacts_project_id" in indexes


@pytest.mark.asyncio
async def test_all_prior_migrations_still_present(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        versions = {r[0] for r in conn.execute("SELECT version FROM sovereign_schema_migrations").fetchall()}
    assert 1 in versions
    assert 2 in versions
    assert 3 in versions
    assert 4 in versions
