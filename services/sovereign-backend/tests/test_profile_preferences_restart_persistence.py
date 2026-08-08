"""Restart persistence tests — Step 26. Profile and preferences survive restart."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.profile.repository import ProfileRepository
from sovereign_backend.preferences.repository import PreferencesRepository


@pytest.mark.asyncio
async def test_profile_survives_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()

    repo1 = ProfileRepository(cfg.db_path)
    repo1.ensure_exists()
    repo1.update("Alice", "Al", "en-US", "America/New_York", 1)

    # Simulate restart
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    assert mgr2.status == "ready"

    repo2 = ProfileRepository(cfg.db_path)
    record = repo2.get()
    assert record is not None
    assert record.display_name == "Alice"
    assert record.locale == "en-US"
    assert record.revision == 2


@pytest.mark.asyncio
async def test_preferences_survive_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()

    repo1 = PreferencesRepository(cfg.db_path)
    repo1.ensure_exists()
    repo1.patch(1, onboarding_completed=True, motion_preference="reduced")

    # Simulate restart
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()

    repo2 = PreferencesRepository(cfg.db_path)
    record = repo2.get()
    assert record is not None
    assert record.onboarding_completed is True
    assert record.motion_preference == "reduced"
    assert record.revision == 2


@pytest.mark.asyncio
async def test_schema_version_stable_across_restart(tmp_path):
    from sovereign_backend.database.migrations import LATEST_VERSION
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr1 = DatabaseManager(cfg)
    await mgr1.initialize()
    v1 = mgr1.schema_version

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    assert mgr2.schema_version == v1 == LATEST_VERSION
