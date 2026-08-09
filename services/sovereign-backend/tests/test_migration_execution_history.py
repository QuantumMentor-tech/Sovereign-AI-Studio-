"""
Migration execution history tests — Step 29.
Verifies sovereign_migration_runs records are created correctly.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_history import MigrationHistoryManager


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_migration_runs_table_exists(ready_db):
    """sovereign_migration_runs table exists after bootstrap."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='sovereign_migration_runs'"
        ).fetchone()
    assert row is not None


@pytest.mark.asyncio
async def test_history_create_run_returns_uuid(ready_db):
    """create_run returns a valid UUID string."""
    import uuid
    hist = MigrationHistoryManager(ready_db._config.db_path)
    run_id = hist.create_run(
        from_version=4,
        target_version=5,
        planned_count=1,
        application_version="0.1.0",
    )
    # Should be parseable as UUID
    uuid.UUID(run_id)


@pytest.mark.asyncio
async def test_history_create_run_inserted_with_running_status(ready_db):
    """create_run inserts a row with status='running'."""
    hist = MigrationHistoryManager(ready_db._config.db_path)
    run_id = hist.create_run(4, 5, 1, "0.1.0")
    runs = hist.get_recent_runs()
    matched = [r for r in runs if r["run_id"] == run_id]
    assert len(matched) == 1
    assert matched[0]["status"] == "running"


@pytest.mark.asyncio
async def test_history_mark_succeeded_updates_status(ready_db):
    """mark_succeeded sets status='succeeded' and applied_count."""
    hist = MigrationHistoryManager(ready_db._config.db_path)
    run_id = hist.create_run(4, 5, 1, "0.1.0")
    hist.mark_succeeded(run_id, applied_count=1)
    runs = hist.get_recent_runs()
    matched = [r for r in runs if r["run_id"] == run_id]
    assert matched[0]["status"] == "succeeded"
    assert matched[0]["applied_migration_count"] == 1


@pytest.mark.asyncio
async def test_history_mark_failed_updates_status(ready_db):
    """mark_failed sets status='failed' and failure_code."""
    hist = MigrationHistoryManager(ready_db._config.db_path)
    run_id = hist.create_run(4, 5, 1, "0.1.0")
    hist.mark_failed(run_id, "test_error", applied_count=0)
    runs = hist.get_recent_runs()
    matched = [r for r in runs if r["run_id"] == run_id]
    assert matched[0]["status"] == "failed"
    assert matched[0]["failure_code"] == "test_error"


@pytest.mark.asyncio
async def test_history_failure_code_truncated_to_64(ready_db):
    """failure_code is truncated to 64 characters."""
    hist = MigrationHistoryManager(ready_db._config.db_path)
    run_id = hist.create_run(4, 5, 1, "0.1.0")
    hist.mark_failed(run_id, "x" * 200, applied_count=0)
    runs = hist.get_recent_runs()
    matched = [r for r in runs if r["run_id"] == run_id]
    assert len(matched[0]["failure_code"]) <= 64


@pytest.mark.asyncio
async def test_history_get_recent_runs_empty_without_runs(tmp_path):
    """get_recent_runs returns [] when no table exists."""
    import sqlite3
    db_path = tmp_path / "empty.db"
    conn = sqlite3.connect(str(db_path))
    conn.close()
    hist = MigrationHistoryManager(db_path)
    assert hist.get_recent_runs() == []


@pytest.mark.asyncio
async def test_history_create_run_graceful_without_table(tmp_path):
    """create_run is a no-op when table doesn't exist."""
    import sqlite3
    db_path = tmp_path / "empty.db"
    conn = sqlite3.connect(str(db_path))
    conn.close()
    hist = MigrationHistoryManager(db_path)
    run_id = hist.create_run(0, 1, 1, "0.1.0")
    assert isinstance(run_id, str)
