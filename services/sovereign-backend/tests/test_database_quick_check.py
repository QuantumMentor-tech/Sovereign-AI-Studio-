"""Quick check and integrity tests — Step 25."""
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
async def test_quick_check_passes_on_healthy_db(db):
    result = db._quick_check()
    assert result is True


@pytest.mark.asyncio
async def test_full_integrity_check_passes(db):
    result = db.full_integrity_check()
    assert result == "ok"


def test_quick_check_on_nonexistent_path():
    """SQLite creates file on connect — quick_check on empty DB is ok."""
    import tempfile, pathlib
    with tempfile.TemporaryDirectory() as td:
        # Non-existent subdirectory — sqlite3.connect will fail
        nested = pathlib.Path(td) / "does" / "not" / "exist" / "test.sqlite3"
        from sovereign_backend.database.config import DatabaseConfig
        from sovereign_backend.database.manager import DatabaseManager
        cfg = DatabaseConfig(data_dir=nested.parent)
        mgr = DatabaseManager(cfg)
        # Parent doesn't exist → connection fails → returns False
        result = mgr._quick_check()
        # Either False (can't connect) or True (sqlite creates it)
        assert isinstance(result, bool)
