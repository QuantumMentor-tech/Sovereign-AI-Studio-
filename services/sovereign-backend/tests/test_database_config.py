"""Database configuration tests — Step 25."""
import os
import pytest
from pathlib import Path
from sovereign_backend.database.config import (
    get_database_config, DatabaseConfig, DATABASE_FILENAME, DEFAULT_BUSY_TIMEOUT_MS,
)


def test_database_filename_is_fixed():
    assert DATABASE_FILENAME == "sovereign.sqlite3"


def test_default_busy_timeout():
    assert DEFAULT_BUSY_TIMEOUT_MS == 5000


def test_get_database_config_requires_data_dir():
    with pytest.raises(ValueError, match="DATA_DIR"):
        get_database_config(environ={})


def test_get_database_config_from_env(tmp_path):
    cfg = get_database_config(environ={"SOVEREIGN_BACKEND_DATA_DIR": str(tmp_path)})
    assert cfg.data_dir == tmp_path.resolve()
    assert cfg.db_path.name == DATABASE_FILENAME
    assert cfg.auto_apply_migrations is False


def test_auto_apply_migrations_can_be_enabled(tmp_path):
    cfg = get_database_config(environ={
        "SOVEREIGN_BACKEND_DATA_DIR": str(tmp_path),
        "SOVEREIGN_BACKEND_AUTO_APPLY_MIGRATIONS": "true",
    })
    assert cfg.auto_apply_migrations is True


def test_busy_timeout_configurable(tmp_path):
    cfg = get_database_config(environ={
        "SOVEREIGN_BACKEND_DATA_DIR": str(tmp_path),
        "SOVEREIGN_BACKEND_SQLITE_BUSY_TIMEOUT_MS": "8000",
    })
    assert cfg.busy_timeout_ms == 8000


def test_database_config_requires_absolute_path():
    with pytest.raises(ValueError):
        DatabaseConfig(data_dir=Path("relative/path"))


def test_database_config_db_path(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    assert cfg.db_path == tmp_path / DATABASE_FILENAME
    assert cfg.db_path.is_absolute()
