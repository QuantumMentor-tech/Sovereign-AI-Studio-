"""SQLite pragma enforcement tests — Step 25."""
import pytest
import sqlite3
from pathlib import Path
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.pragmas import apply_connection_pragmas, verify_pragmas, apply_wal_mode


@pytest.fixture
def db_path(tmp_path) -> Path:
    return tmp_path / "test.sqlite3"


def test_foreign_keys_enabled(db_path):
    with open_connection(db_path) as conn:
        pragmas = verify_pragmas(conn)
    assert pragmas["foreign_keys"] == 1


def test_busy_timeout_set(db_path):
    with open_connection(db_path, busy_timeout_ms=7000) as conn:
        pragmas = verify_pragmas(conn)
    assert pragmas["busy_timeout"] == 7000


def test_synchronous_normal(db_path):
    with open_connection(db_path) as conn:
        pragmas = verify_pragmas(conn)
    # NORMAL = 1
    assert pragmas["synchronous"] == 1


def test_wal_mode(db_path):
    with open_connection(db_path) as conn:
        mode = apply_wal_mode(conn)
    assert mode == "wal"


def test_wal_persists_across_connections(db_path):
    with open_connection(db_path) as conn:
        apply_wal_mode(conn)
    # Open a new connection and verify WAL still set
    with open_connection(db_path) as conn:
        pragmas = verify_pragmas(conn)
    assert pragmas["journal_mode"] == "wal"


def test_no_dangerous_pragmas():
    """Verify we never enable dangerous pragmas."""
    import inspect
    from sovereign_backend.database import pragmas as p_mod
    src = inspect.getsource(p_mod)
    assert "synchronous = OFF" not in src
    assert "journal_mode = MEMORY" not in src
    assert "foreign_keys = OFF" not in src
