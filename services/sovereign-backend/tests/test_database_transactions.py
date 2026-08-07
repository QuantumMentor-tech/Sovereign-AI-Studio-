"""Transaction helper tests — Step 25."""
import pytest
from pathlib import Path
from sovereign_backend.database.transactions import (
    read_transaction, write_transaction, migration_transaction,
)
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.pragmas import apply_wal_mode


@pytest.fixture
def db_path(tmp_path) -> Path:
    p = tmp_path / "tx.sqlite3"
    with open_connection(p) as conn:
        apply_wal_mode(conn)
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, val TEXT)")
    return p


def test_write_transaction_commits(db_path):
    with write_transaction(db_path) as conn:
        conn.execute("INSERT INTO items (val) VALUES ('hello')")
    with read_transaction(db_path) as conn:
        row = conn.execute("SELECT val FROM items WHERE val='hello'").fetchone()
    assert row is not None


def test_write_transaction_rolls_back_on_error(db_path):
    try:
        with write_transaction(db_path) as conn:
            conn.execute("INSERT INTO items (val) VALUES ('should_rollback')")
            raise ValueError("forced failure")
    except ValueError:
        pass
    with read_transaction(db_path) as conn:
        row = conn.execute("SELECT val FROM items WHERE val='should_rollback'").fetchone()
    assert row is None


def test_migration_transaction_commits(db_path):
    with migration_transaction(db_path) as conn:
        conn.execute("INSERT INTO items (val) VALUES ('migrated')")
    with read_transaction(db_path) as conn:
        row = conn.execute("SELECT val FROM items WHERE val='migrated'").fetchone()
    assert row is not None


def test_migration_transaction_rolls_back(db_path):
    try:
        with migration_transaction(db_path) as conn:
            conn.execute("INSERT INTO items (val) VALUES ('no_commit')")
            raise RuntimeError("migration failure")
    except RuntimeError:
        pass
    with read_transaction(db_path) as conn:
        row = conn.execute("SELECT val FROM items WHERE val='no_commit'").fetchone()
    assert row is None
