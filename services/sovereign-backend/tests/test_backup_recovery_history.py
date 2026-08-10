"""Recovery history manager tests — Step 30."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.backup.recovery_history import RecoveryHistoryManager


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_backup_history_table_exists(ready_db):
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE name='sovereign_backup_history'"
        ).fetchone()
    assert row is not None


@pytest.mark.asyncio
async def test_recovery_operations_table_exists(ready_db):
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE name='sovereign_recovery_operations'"
        ).fetchone()
    assert row is not None


@pytest.mark.asyncio
async def test_record_backup_lifecycle(ready_db):
    hist = RecoveryHistoryManager(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    backup_id = "test-backup-001"
    hist.record_backup_start(backup_id, database_schema_version=6)
    hist.record_backup_complete(backup_id, size_bytes=1024, checksum_short="abcdef12")
    rows = hist.get_backup_history()
    matched = [r for r in rows if r["backup_id"] == backup_id]
    assert len(matched) == 1
    assert matched[0]["status"] == "completed"
    assert matched[0]["size_bytes"] == 1024


@pytest.mark.asyncio
async def test_record_backup_failure(ready_db):
    hist = RecoveryHistoryManager(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    backup_id = "fail-backup-001"
    hist.record_backup_start(backup_id, 6)
    hist.record_backup_failed(backup_id, "backup_error_code")
    rows = hist.get_backup_history()
    matched = [r for r in rows if r["backup_id"] == backup_id]
    assert matched[0]["status"] == "failed"
    assert matched[0]["failure_code"] == "backup_error_code"


@pytest.mark.asyncio
async def test_record_recovery_lifecycle(ready_db):
    hist = RecoveryHistoryManager(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    op_id = "test-op-001"
    hist.record_recovery_start(op_id, "full-restore", "1.0", 6)
    hist.record_recovery_complete(op_id)
    rows = hist.get_recovery_history()
    matched = [r for r in rows if r["operation_id"] == op_id]
    assert len(matched) == 1
    assert matched[0]["status"] == "completed"


@pytest.mark.asyncio
async def test_record_recovery_rolled_back(ready_db):
    hist = RecoveryHistoryManager(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    op_id = "rollback-op-001"
    hist.record_recovery_start(op_id, "full-restore", "1.0", 6)
    hist.record_recovery_failed(op_id, "restore_failed", rolled_back=True)
    rows = hist.get_recovery_history()
    matched = [r for r in rows if r["operation_id"] == op_id]
    assert matched[0]["status"] == "rolled-back"
    assert matched[0]["rolled_back"] == 1


@pytest.mark.asyncio
async def test_history_empty_without_table(tmp_path):
    import sqlite3
    db_path = tmp_path / "empty.db"
    conn = sqlite3.connect(str(db_path))
    conn.close()
    hist = RecoveryHistoryManager(db_path)
    assert hist.get_backup_history() == []
    assert hist.get_recovery_history() == []


@pytest.mark.asyncio
async def test_failure_code_truncated(ready_db):
    hist = RecoveryHistoryManager(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    op_id = "trunc-op"
    hist.record_recovery_start(op_id, "full-restore", None, None)
    hist.record_recovery_failed(op_id, "x" * 200)
    rows = hist.get_recovery_history()
    matched = [r for r in rows if r["operation_id"] == op_id]
    assert len(matched[0]["failure_code"]) <= 64
