"""Migration rollback tests — Step 25."""
import pytest
import sqlite3
from pathlib import Path
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.pragmas import apply_wal_mode
from sovereign_backend.database.migrations import MigrationEngine


@pytest.fixture
def db_path(tmp_path) -> Path:
    """Create a minimal database with migration table but no migrations applied."""
    p = tmp_path / "test.sqlite3"
    with open_connection(p) as conn:
        apply_wal_mode(conn)
        conn.execute("BEGIN")
        conn.execute(
            "CREATE TABLE sovereign_schema_migrations "
            "(version INTEGER PRIMARY KEY, name TEXT, checksum TEXT, applied_at TEXT, application_version TEXT)"
        )
        conn.execute(
            "CREATE TABLE sovereign_database_metadata "
            "(key TEXT PRIMARY KEY, value TEXT, updated_at TEXT)"
        )
        conn.execute("COMMIT")
    return p


def test_failed_migration_rolls_back(tmp_path):
    """A migration that raises an error leaves no partial schema."""
    from unittest.mock import patch

    p = tmp_path / "rollback_test.sqlite3"
    engine = MigrationEngine(p)

    # Monkey-patch the apply function to fail mid-way
    from sovereign_backend.database import migration_definitions
    original_apply = migration_definitions.MIGRATION_V0001.apply

    def failing_apply(conn):
        # Apply the first SQL statement then raise
        conn.execute(
            "CREATE TABLE sovereign_schema_migrations "
            "(version INTEGER PRIMARY KEY, name TEXT, checksum TEXT, applied_at TEXT, application_version TEXT)"
        )
        raise RuntimeError("forced migration failure")

    migration_definitions.MIGRATION_V0001.apply = failing_apply
    try:
        with pytest.raises(Exception):
            engine.bootstrap()
    finally:
        migration_definitions.MIGRATION_V0001.apply = original_apply

    # The database should not exist OR should have no partial schema
    # because the transaction rolled back
    if p.exists():
        with open_connection(p) as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        # No tables committed (migration rolled back)
        assert not tables


def test_bootstrap_is_atomic(tmp_path):
    """Fresh bootstrap applies all migrations atomically or not at all."""
    from sovereign_backend.database.config import DatabaseConfig
    cfg = DatabaseConfig(data_dir=tmp_path)
    engine = MigrationEngine(cfg.db_path)
    engine.bootstrap()

    # Verify both system tables exist
    with open_connection(cfg.db_path) as conn:
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
    assert "sovereign_schema_migrations" in tables
    assert "sovereign_database_metadata" in tables
