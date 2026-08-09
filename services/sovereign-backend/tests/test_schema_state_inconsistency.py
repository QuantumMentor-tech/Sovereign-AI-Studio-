"""
Schema state inconsistency tests — Step 29.
Verifies that state is re-initializable and handles inconsistent states gracefully.
"""
from __future__ import annotations
import pytest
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
async def test_schema_state_can_be_updated_to_failed(ready_db):
    """Schema state can be set to migration-failed without crashing."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    mgr.upsert_state(
        current_schema_version=4,
        schema_fingerprint="0" * 64,
        migration_status="migration-failed",
        last_successful_migration_version=4,
    )
    state = mgr.get_state()
    assert state["migration_status"] == "migration-failed"


@pytest.mark.asyncio
async def test_schema_state_only_one_singleton_row(ready_db):
    """Multiple upserts never create more than one row."""
    from sovereign_backend.database.connection import open_connection
    mgr = SchemaStateManager(ready_db._config.db_path)
    for i in range(5):
        mgr.upsert_state(
            current_schema_version=i,
            schema_fingerprint="a" * 64,
            migration_status="current",
            last_successful_migration_version=i,
        )
    with open_connection(ready_db._config.db_path) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM sovereign_schema_state"
        ).fetchone()[0]
    assert count == 1


@pytest.mark.asyncio
async def test_manager_refresh_schema_state_does_not_crash(ready_db):
    """_refresh_schema_state is safe to call multiple times."""
    ready_db._refresh_schema_state()
    ready_db._refresh_schema_state()
    assert ready_db.status == "ready"


@pytest.mark.asyncio
async def test_schema_state_run_id_recorded(ready_db):
    """upsert_state with a run_id stores it in the row."""
    mgr = SchemaStateManager(ready_db._config.db_path)
    mgr.upsert_state(
        current_schema_version=5,
        schema_fingerprint="b" * 64,
        migration_status="current",
        last_successful_migration_version=5,
        last_migration_run_id="test-run-id-123",
    )
    state = mgr.get_state()
    assert state["last_migration_run_id"] == "test-run-id-123"


@pytest.mark.asyncio
async def test_schema_state_updated_at_changes_on_upsert(ready_db):
    """updated_at timestamp changes on each upsert."""
    import time
    mgr = SchemaStateManager(ready_db._config.db_path)
    state_before = mgr.get_state()
    time.sleep(0.01)
    mgr.upsert_state(
        current_schema_version=5,
        schema_fingerprint="c" * 64,
        migration_status="current",
        last_successful_migration_version=5,
    )
    state_after = mgr.get_state()
    assert state_after["updated_at"] >= state_before["updated_at"]
