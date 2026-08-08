"""Profile and preferences privacy boundary tests — Step 26."""
import pytest
import pathlib
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection


@pytest.mark.asyncio
async def test_no_secret_columns_in_profile_table(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        cols = [row[1] for row in conn.execute("PRAGMA table_info(sovereign_user_profile)").fetchall()]
    for bad in ("password", "token", "secret", "email", "avatar", "api_key", "address", "location"):
        assert bad not in cols, f"Forbidden column: {bad}"


@pytest.mark.asyncio
async def test_no_secret_columns_in_preferences_table(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        cols = [row[1] for row in conn.execute("PRAGMA table_info(sovereign_user_preferences)").fetchall()]
    for bad in ("theme", "api_key", "provider", "database_path", "backend_port", "custom_css"):
        assert bad not in cols, f"Forbidden column: {bad}"


def test_profile_models_no_secret_fields():
    from sovereign_backend.profile.models import ProfileUpdateRequest
    fields = ProfileUpdateRequest.model_fields
    for bad in ("password", "token", "email", "avatar", "api_key", "address"):
        assert bad not in fields, f"Forbidden field: {bad}"


def test_preferences_models_no_secret_fields():
    from sovereign_backend.preferences.models import PreferencesPatchRequest
    fields = PreferencesPatchRequest.model_fields
    for bad in ("theme", "api_key", "provider", "database_path"):
        assert bad not in fields, f"Forbidden field: {bad}"


def test_health_does_not_expose_profile_values(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    data = resp.json()
    profile_comp = next((c for c in data["components"] if c["name"] == "user-profile"), None)
    # Should be present but not expose values
    assert profile_comp is not None
    assert "display_name" not in str(profile_comp)
    assert "locale" not in str(profile_comp)


def test_no_external_url_in_profile_package():
    import re
    src_dir = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "profile"
    for f in src_dir.rglob("*.py"):
        src = f.read_text()
        assert not re.search(r"https?://(?!127\.0\.0\.1)", src)
