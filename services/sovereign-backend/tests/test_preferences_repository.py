"""Preferences repository tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.preferences.repository import PreferencesRepository
from sovereign_backend.preferences.models import PREFERENCES_ID


@pytest.fixture
async def repo(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return PreferencesRepository(cfg.db_path)


@pytest.mark.asyncio
async def test_ensure_exists_creates_preferences(repo):
    record = repo.ensure_exists()
    assert record is not None
    assert record.preferences_id == PREFERENCES_ID
    assert record.revision == 1


@pytest.mark.asyncio
async def test_defaults_are_correct(repo):
    record = repo.ensure_exists()
    assert record.onboarding_completed is False
    assert record.sidebar_collapsed is False
    assert record.restore_last_route is True
    assert record.last_route_id == "home"
    assert record.motion_preference == "system"


@pytest.mark.asyncio
async def test_patch_onboarding_completed(repo):
    repo.ensure_exists()
    updated = repo.patch(1, onboarding_completed=True)
    assert updated is not None
    assert updated.onboarding_completed is True
    assert updated.revision == 2


@pytest.mark.asyncio
async def test_patch_sidebar_collapsed(repo):
    repo.ensure_exists()
    updated = repo.patch(1, sidebar_collapsed=True)
    assert updated is not None
    assert updated.sidebar_collapsed is True


@pytest.mark.asyncio
async def test_patch_motion_preference(repo):
    repo.ensure_exists()
    updated = repo.patch(1, motion_preference="reduced")
    assert updated is not None
    assert updated.motion_preference == "reduced"


@pytest.mark.asyncio
async def test_revision_conflict_returns_none(repo):
    repo.ensure_exists()
    result = repo.patch(999, onboarding_completed=True)
    assert result is None


@pytest.mark.asyncio
async def test_ensure_exists_idempotent(repo):
    r1 = repo.ensure_exists()
    r2 = repo.ensure_exists()
    assert r1.preferences_id == r2.preferences_id
