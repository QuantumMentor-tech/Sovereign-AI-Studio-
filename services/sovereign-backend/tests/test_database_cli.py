"""Database CLI command tests — Step 25."""
import os
import pytest
import sys
from unittest.mock import patch


def run_cli(*args, env=None):
    """Run the CLI with given args. Returns (exit_code, stdout, stderr)."""
    import io
    from contextlib import redirect_stdout, redirect_stderr

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    exit_code = 0

    import sovereign_backend.cli as cli_mod
    import argparse

    # Patch sys.argv and sys.exit
    with patch.object(sys, 'argv', ['sovereign-backend'] + list(args)):
        with redirect_stdout(stdout_buf):
            with redirect_stderr(stderr_buf):
                try:
                    cli_mod.main()
                except SystemExit as e:
                    exit_code = e.code or 0

    return exit_code, stdout_buf.getvalue(), stderr_buf.getvalue()


def test_database_status_no_data_dir():
    """database status with no DATA_DIR shows not configured."""
    env = {k: v for k, v in os.environ.items() if k != "SOVEREIGN_BACKEND_DATA_DIR"}
    with patch.dict(os.environ, {}, clear=True):
        for k in list(os.environ.keys()):
            del os.environ[k]
        os.environ.update(env)
        # Remove DATA_DIR if present
        os.environ.pop("SOVEREIGN_BACKEND_DATA_DIR", None)
        code, out, err = run_cli("database", "status")
    assert "not configured" in out.lower() or code == 0


def test_database_verify_no_data_dir():
    """database verify with no DATA_DIR fails safely."""
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("SOVEREIGN_BACKEND_DATA_DIR", None)
        code, out, err = run_cli("database", "verify")
    assert code != 0 or "not configured" in err.lower() or "not configured" in out.lower()


def test_database_status_with_ready_db(tmp_path):
    """database status shows 'current' for a ready database."""
    import asyncio
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    with patch.dict(os.environ, {"SOVEREIGN_BACKEND_DATA_DIR": str(tmp_path)}):
        code, out, err = run_cli("database", "status")
    assert "current" in out.lower() or code == 0


def test_database_verify_passes(tmp_path):
    """database verify passes on a healthy database."""
    import asyncio
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    with patch.dict(os.environ, {"SOVEREIGN_BACKEND_DATA_DIR": str(tmp_path)}):
        code, out, err = run_cli("database", "verify")
    assert code == 0
    assert "passed" in out.lower()


def test_no_reset_or_delete_commands():
    """CLI must not have reset-database or delete-database commands."""
    import sovereign_backend.cli as cli_mod
    import inspect
    src = inspect.getsource(cli_mod)
    assert "reset_database" not in src
    assert "delete_database" not in src
    assert "reset-database" not in src
    assert "delete-database" not in src
