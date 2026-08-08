"""Profile repository tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.profile.repository import ProfileRepository
from sovereign_backend.profile.models import PROFILE_ID


@pytest.fixture
async def db_path(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


@pytest.mark.asyncio
async def test_ensure_exists_creates_profile(db_path):
    repo = ProfileRepository(db_path)
    record = repo.ensure_exists()
    assert record is not None
    assert record.profile_id == PROFILE_ID
    assert record.revision == 1


@pytest.mark.asyncio
async def test_defaults_are_correct(db_path):
    repo = ProfileRepository(db_path)
    record = repo.ensure_exists()
    assert record.display_name is None
    assert record.preferred_name is None
    assert record.locale == "en"
    assert record.time_zone == "UTC"


@pytest.mark.asyncio
async def test_update_increments_revision(db_path):
    repo = ProfileRepository(db_path)
    repo.ensure_exists()
    updated = repo.update("Alice", None, "en-US", "America/New_York", 1)
    assert updated is not None
    assert updated.revision == 2
    assert updated.display_name == "Alice"


@pytest.mark.asyncio
async def test_revision_conflict_returns_none(db_path):
    repo = ProfileRepository(db_path)
    repo.ensure_exists()
    result = repo.update("Alice", None, "en", "UTC", 999)  # Wrong revision
    assert result is None


@pytest.mark.asyncio
async def test_ensure_exists_idempotent(db_path):
    repo = ProfileRepository(db_path)
    r1 = repo.ensure_exists()
    r2 = repo.ensure_exists()
    assert r1.profile_id == r2.profile_id
    assert r1.revision == r2.revision
