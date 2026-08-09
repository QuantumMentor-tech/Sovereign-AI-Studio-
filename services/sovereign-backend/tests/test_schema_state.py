"""
Schema state manager tests — Step 29.
Verifies sovereign_schema_state singleton lifecycle.
"""
from __future__ import annotations
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.schema_state import SchemaStateManager, SCHEMA_STATE_ID


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_schema_state_table_exists_after_bootstrap(ready_db):
    """sovereign_schema_state table exists after fresh bootstrap."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='sovereign_schema_state'"
        ).fetchone()
    assert row is not None


@pytest.mark.asyncio
async def test_schema_state_singleton_row_exists(ready_db):
    """Exactly one schema state row with local-schema id exists after bootstrap."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    state = mgr.get_state()
    assert state is not None
    assert state["state_id"] == SCHEMA_STATE_ID


@pytest.mark.asyncio
async def test_schema_state_version_matches_latest(ready_db):
    """State current_schema_version matches LATEST_VERSION."""
    from sovereign_backend.database.migrations import LATEST_VERSION
    mgr = SchemaStateManager(ready_db._config.db_path)
    state = mgr.get_state()
    assert state["current_schema_version"] == LATEST_VERSION


@pytest.mark.asyncio
async def test_schema_state_migration_status_current(ready_db):
    """Migration status is 'current' after clean bootstrap."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    state = mgr.get_state()
    assert state["migration_status"] == "current"


@pytest.mark.asyncio
async def test_schema_state_fingerprint_non_empty(ready_db):
    """Schema fingerprint is a 64-char hex string."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    state = mgr.get_state()
    fp = state["schema_fingerprint"]
    assert len(fp) == 64
    assert all(c in "0123456789abcdef" for c in fp)


@pytest.mark.asyncio
async def test_schema_state_upsert_updates_existing(ready_db):
    """Upsert updates existing row rather than inserting a duplicate."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    mgr.upsert_state(
        current_schema_version=99,
        schema_fingerprint="a" * 64,
        migration_status="migration-required",
        last_successful_migration_version=4,
    )
    state = mgr.get_state()
    assert state["current_schema_version"] == 99
    assert state["migration_status"] == "migration-required"


@pytest.mark.asyncio
async def test_schema_state_graceful_when_table_missing(tmp_path):
    """get_state returns None when table does not exist."""
    # Use an in-memory path that won't have the table
    db_path = tmp_path / "empty.db"
    import sqlite3
    # Create an empty database with no tables
    conn = sqlite3.connect(str(db_path))
    conn.close()
    mgr = SchemaStateManager(db_path)
    state = mgr.get_state()
    assert state is None


@pytest.mark.asyncio
async def test_schema_state_upsert_graceful_when_table_missing(tmp_path):
    """upsert_state is a no-op when table doesn't exist (no exception)."""
    db_path = tmp_path / "empty.db"
    import sqlite3
    conn = sqlite3.connect(str(db_path))
    conn.close()
    mgr = SchemaStateManager(db_path)
    # Must not raise
    mgr.upsert_state(
        current_schema_version=1,
        schema_fingerprint="0" * 64,
        migration_status="current",
        last_successful_migration_version=1,
    )
