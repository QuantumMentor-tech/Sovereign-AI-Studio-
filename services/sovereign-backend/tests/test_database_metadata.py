"""Database metadata tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.fixture
async def db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_database_id_stable_across_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()
    id1 = mgr1.get_metadata("database_id")

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    id2 = mgr2.get_metadata("database_id")

    assert id1 == id2


@pytest.mark.asyncio
async def test_database_id_not_reused_across_fresh_databases(tmp_path):
    import tempfile, pathlib
    dir1 = pathlib.Path(tmp_path) / "db1"
    dir2 = pathlib.Path(tmp_path) / "db2"
    dir1.mkdir(); dir2.mkdir()

    mgr1 = DatabaseManager(DatabaseConfig(data_dir=dir1))
    mgr2 = DatabaseManager(DatabaseConfig(data_dir=dir2))
    await mgr1.initialize()
    await mgr2.initialize()

    assert mgr1.get_metadata("database_id") != mgr2.get_metadata("database_id")


@pytest.mark.asyncio
async def test_schema_version_metadata_matches_manager(db):
    from sovereign_backend.database.migrations import LATEST_VERSION
    meta_version = db.get_metadata("schema_version")
    assert int(meta_version) == LATEST_VERSION == db.schema_version


@pytest.mark.asyncio
async def test_created_at_is_iso8601(db):
    import re
    created_at = db.get_metadata("created_at")
    assert re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", created_at)


@pytest.mark.asyncio
async def test_get_metadata_returns_none_for_missing_key(db):
    result = db.get_metadata("nonexistent_key")
    assert result is None
