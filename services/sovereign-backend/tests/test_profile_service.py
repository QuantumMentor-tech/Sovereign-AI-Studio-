"""Profile service tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.profile.service import ProfileService
from sovereign_backend.profile.models import ProfileUpdateRequest


@pytest.fixture
async def svc(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return ProfileService(cfg.db_path)


@pytest.mark.asyncio
async def test_get_profile_returns_defaults(svc):
    profile = await svc.get_profile()
    assert profile.locale == "en"
    assert profile.time_zone == "UTC"
    assert profile.revision == 1


@pytest.mark.asyncio
async def test_update_profile_succeeds(svc):
    req = ProfileUpdateRequest(
        display_name="Alice",
        locale="en-US",
        time_zone="America/New_York",
        expected_revision=1,
    )
    response, conflict = await svc.update_profile(req)
    assert conflict is False
    assert response.display_name == "Alice"
    assert response.revision == 2


@pytest.mark.asyncio
async def test_update_profile_conflict(svc):
    req = ProfileUpdateRequest(
        locale="en",
        time_zone="UTC",
        expected_revision=999,
    )
    response, conflict = await svc.update_profile(req)
    assert conflict is True
