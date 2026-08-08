"""Profile revision conflict tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.profile.repository import ProfileRepository


@pytest.fixture
async def repo(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    r = ProfileRepository(cfg.db_path)
    r.ensure_exists()
    return r


@pytest.mark.asyncio
async def test_correct_revision_succeeds(repo):
    result = repo.update("Alice", None, "en", "UTC", 1)
    assert result is not None
    assert result.revision == 2


@pytest.mark.asyncio
async def test_wrong_revision_returns_none(repo):
    result = repo.update("Alice", None, "en", "UTC", 5)
    assert result is None


@pytest.mark.asyncio
async def test_stale_revision_after_update_fails(repo):
    repo.update("Alice", None, "en", "UTC", 1)
    # Revision is now 2 — try with 1 again
    result = repo.update("Bob", None, "en", "UTC", 1)
    assert result is None


@pytest.mark.asyncio
async def test_correct_revision_after_update_succeeds(repo):
    repo.update("Alice", None, "en", "UTC", 1)
    result = repo.update("Bob", None, "en", "UTC", 2)
    assert result is not None
    assert result.revision == 3
    assert result.display_name == "Bob"
