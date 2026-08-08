"""Preferences service tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.preferences.service import PreferencesService
from sovereign_backend.preferences.models import PreferencesPatchRequest


@pytest.fixture
async def svc(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return PreferencesService(cfg.db_path)


@pytest.mark.asyncio
async def test_get_preferences_returns_defaults(svc):
    prefs = await svc.get_preferences()
    assert prefs.onboarding_completed is False
    assert prefs.motion_preference == "system"
    assert prefs.revision == 1


@pytest.mark.asyncio
async def test_patch_preferences_succeeds(svc):
    req = PreferencesPatchRequest(
        onboarding_completed=True,
        motion_preference="reduced",
        expected_revision=1,
    )
    response, conflict = await svc.patch_preferences(req)
    assert conflict is False
    assert response.onboarding_completed is True
    assert response.motion_preference == "reduced"
    assert response.revision == 2


@pytest.mark.asyncio
async def test_patch_preferences_conflict(svc):
    req = PreferencesPatchRequest(expected_revision=999)
    response, conflict = await svc.patch_preferences(req)
    assert conflict is True
