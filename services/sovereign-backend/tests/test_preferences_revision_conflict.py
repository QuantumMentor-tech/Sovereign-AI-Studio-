"""Preferences revision conflict tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.preferences.repository import PreferencesRepository


@pytest.fixture
async def repo(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    r = PreferencesRepository(cfg.db_path)
    r.ensure_exists()
    return r


@pytest.mark.asyncio
async def test_correct_revision_succeeds(repo):
    result = repo.patch(1, onboarding_completed=True)
    assert result is not None
    assert result.revision == 2


@pytest.mark.asyncio
async def test_wrong_revision_returns_none(repo):
    result = repo.patch(5, onboarding_completed=True)
    assert result is None


@pytest.mark.asyncio
async def test_stale_revision_after_update_fails(repo):
    repo.patch(1, sidebar_collapsed=True)
    result = repo.patch(1, sidebar_collapsed=False)  # Still revision 1
    assert result is None


@pytest.mark.asyncio
async def test_correct_updated_revision_succeeds(repo):
    repo.patch(1, sidebar_collapsed=True)
    result = repo.patch(2, sidebar_collapsed=False)
    assert result is not None
    assert result.revision == 3
