"""Database integrity failure tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.errors import ERR_DATABASE_INTEGRITY_FAILED


def test_quick_check_failure_prevents_ready(tmp_path, monkeypatch):
    """If quick check fails, database does not reach 'ready' state."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)

    # Make quick_check always return False
    monkeypatch.setattr(mgr, "_quick_check", lambda: False)

    import asyncio
    with pytest.raises(ValueError) as exc_info:
        asyncio.run(mgr.initialize())

    assert ERR_DATABASE_INTEGRITY_FAILED in str(exc_info.value)
    assert mgr.status == "integrity-failed"


def test_integrity_failed_error_message():
    from sovereign_backend.database.errors import get_database_safe_message
    msg = get_database_safe_message(ERR_DATABASE_INTEGRITY_FAILED)
    assert "integrity" in msg.lower()
    assert ".sqlite3" not in msg
