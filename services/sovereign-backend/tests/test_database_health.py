"""Database health integration tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.health import get_database_component_health


def test_none_manager_is_not_configured():
    comp = get_database_component_health(None)
    assert comp.status == "not-configured"
    assert comp.name == "database"


@pytest.mark.asyncio
async def test_ready_manager_is_healthy(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    comp = get_database_component_health(mgr)
    assert comp.status == "healthy"


def test_database_health_in_deep_health(client, auth_header):
    """Deep health endpoint shows database component."""
    resp = client.get("/api/v1/health/details", headers=auth_header)
    assert resp.status_code == 200
    data = resp.json()
    db_comp = next((c for c in data["components"] if c["name"] == "database"), None)
    assert db_comp is not None
    # In unit tests, db_manager is None → not-configured
    assert db_comp["status"] == "not-configured"


def test_no_db_path_in_health_response(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    text = resp.text
    assert "sovereign.sqlite3" not in text
    assert "sovereign-data" not in text
