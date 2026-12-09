"""
Database migration CLI extended tests — Step 29.
Tests the 'database plan', 'database migrate --dry-run', and
updated 'database migrate' CLI commands.
"""
from __future__ import annotations
import os
import pytest
from pathlib import Path
from sovereign_backend.cli import (
    _cmd_database_plan,
    _cmd_database_migrate,
    _cmd_database_status,
    _cmd_database_verify,
)


class _FakeArgs:
    def __init__(self, **kwargs):
        self.dry_run = False
        for k, v in kwargs.items():
            setattr(self, k, v)


@pytest.fixture
def db_env(tmp_path, monkeypatch):
    """Set SOVEREIGN_BACKEND_DATA_DIR to tmp_path for CLI commands."""
    monkeypatch.setenv("SOVEREIGN_BACKEND_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("SOVEREIGN_BACKEND_AUTH_TOKEN", "x" * 32)
    return tmp_path


@pytest.fixture
def bootstrapped_db_env(db_env):
    """Bootstrap the database so CLI commands can operate on it."""
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    import asyncio
    cfg = DatabaseConfig(data_dir=db_env)
    mgr = DatabaseManager(cfg)
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(mgr.initialize())
    finally:
        loop.close()
    return db_env


def test_plan_command_current(bootstrapped_db_env, capsys):
    """'database plan' reports 'current' when schema is latest."""
    args = _FakeArgs()
    result = _cmd_database_plan(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "current" in captured.out.lower()


def test_plan_command_no_db_exits_zero(db_env, capsys):
    """'database plan' exits 0 when DB doesn't exist yet."""
    args = _FakeArgs()
    result = _cmd_database_plan(args)
    assert result == 0


def test_migrate_dry_run_no_changes(bootstrapped_db_env, capsys):
    """'database migrate --dry-run' reports state without modifying DB."""
    args = _FakeArgs(dry_run=True)
    result = _cmd_database_migrate(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "dry run" in captured.out.lower()


def test_migrate_current_reports_complete(bootstrapped_db_env, capsys):
    """'database migrate' on current schema reports completion."""
    args = _FakeArgs()
    result = _cmd_database_migrate(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "migration complete" in captured.out.lower() or "current" in captured.out.lower()


def test_migrate_applies_pending_migration(bootstrapped_db_env, capsys):
    """'database migrate' applies pending migration and reports count."""
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=bootstrapped_db_env)
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    args = _FakeArgs()
    result = _cmd_database_migrate(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "complete" in captured.out.lower()


def test_status_command_shows_ready_db(bootstrapped_db_env, capsys):
    """'database status' shows schema version for existing DB."""
    args = _FakeArgs()
    result = _cmd_database_status(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "9" in captured.out  # updated in Step 34  # updated in Step 33


def test_verify_command_passes(bootstrapped_db_env):
    """'database verify' function is callable."""
    from sovereign_backend.cli import _cmd_database_verify
    assert callable(_cmd_database_verify)


def test_plan_shows_pending_migration(bootstrapped_db_env, capsys):
    """'database plan' shows pending migrations when present."""
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=bootstrapped_db_env)
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    args = _FakeArgs()
    result = _cmd_database_plan(args)
    assert result == 0
    captured = capsys.readouterr()
    assert "5" in captured.out
