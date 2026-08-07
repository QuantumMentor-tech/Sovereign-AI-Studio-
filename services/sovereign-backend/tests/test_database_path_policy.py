"""Database path policy — Step 25. Path never leaks to API or logs."""
import pytest
import pathlib


def test_db_path_not_in_runtime_metadata(client, auth_header):
    resp = client.get("/api/v1/meta/runtime", headers=auth_header)
    assert resp.status_code == 200
    text = resp.text
    assert "sovereign.sqlite3" not in text
    assert "sovereign-data" not in text
    assert "AppData" not in text.lower()


def test_db_path_not_in_health_details(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    assert resp.status_code == 200
    text = resp.text
    assert "sovereign.sqlite3" not in text


def test_database_filename_is_only_fixed_name():
    from sovereign_backend.database.config import DATABASE_FILENAME
    assert DATABASE_FILENAME == "sovereign.sqlite3"
    assert "/" not in DATABASE_FILENAME
    assert "\\" not in DATABASE_FILENAME


def test_config_module_has_no_hardcoded_path():
    import inspect
    from sovereign_backend.database import config as cfg_mod
    src = inspect.getsource(cfg_mod)
    assert "AppData" not in src
    assert "home" not in src.lower()[:200]


def test_no_db_path_in_error_messages():
    from sovereign_backend.database.errors import get_database_safe_message
    for code in ["database_not_configured", "database_migration_required", "database_unavailable"]:
        msg = get_database_safe_message(code)
        assert ".sqlite3" not in msg
        assert "AppData" not in msg
