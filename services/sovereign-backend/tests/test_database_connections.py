"""Connection factory tests — Step 25."""
import pytest
import sqlite3
from pathlib import Path
from sovereign_backend.database.connection import open_connection


@pytest.fixture
def db_path(tmp_path) -> Path:
    return tmp_path / "test.sqlite3"


def test_connection_opens_and_closes(db_path):
    with open_connection(db_path) as conn:
        assert conn is not None
        result = conn.execute("SELECT 1").fetchone()
        assert result[0] == 1


def test_row_factory_is_sqlite_row(db_path):
    with open_connection(db_path) as conn:
        conn.execute("CREATE TABLE t (id INTEGER, name TEXT)")
        conn.execute("INSERT INTO t VALUES (1, 'test')")
        row = conn.execute("SELECT id, name FROM t").fetchone()
    assert isinstance(row, sqlite3.Row)
    assert row["name"] == "test"


def test_connection_closes_after_context_exit(db_path):
    conn_ref = None
    with open_connection(db_path) as conn:
        conn_ref = conn
    # After context exit, connection should be closed (raises on use)
    with pytest.raises(Exception):
        conn_ref.execute("SELECT 1")


def test_connection_closes_on_exception(db_path):
    conn_ref = None
    try:
        with open_connection(db_path) as conn:
            conn_ref = conn
            raise ValueError("test error")
    except ValueError:
        pass
    with pytest.raises(Exception):
        conn_ref.execute("SELECT 1")


def test_no_global_connection_on_import():
    """Connection factory does not create a global connection on import."""
    import sovereign_backend.database.connection as cm
    # No module-level connection attribute
    assert not hasattr(cm, "_global_conn")
    assert not hasattr(cm, "connection")
