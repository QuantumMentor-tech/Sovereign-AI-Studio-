"""Future schema rejection tests — Step 25."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION, MigrationError


@pytest.mark.asyncio
async def test_future_schema_rejected(tmp_path):
    """A database with a schema version higher than LATEST_VERSION is rejected."""
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    # Inject a future migration record
    future_version = LATEST_VERSION + 10
    from sovereign_backend.database.connection import open_connection
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (?, 'future-migration', 'fakechecksum', '2026-01-01T00:00:00Z', '99.0.0')",
            (future_version,)
        )
        conn.execute("COMMIT")

    mgr2 = DatabaseManager(cfg)
    with pytest.raises((ValueError, Exception)) as exc_info:
        await mgr2.initialize()
    err = str(exc_info.value)
    assert "schema_too_new" in err or "too_new" in err or mgr2.status == "schema-too-new"


def test_future_schema_error_code_exists():
    from sovereign_backend.database.errors import ERR_DATABASE_SCHEMA_TOO_NEW
    assert ERR_DATABASE_SCHEMA_TOO_NEW == "database_schema_too_new"
