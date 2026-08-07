"""Migration checksum tests — Step 25."""
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import MigrationEngine, MigrationError


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_valid_checksum_accepted(ready_db):
    """Re-opening does not fail checksum verification."""
    cfg = DatabaseConfig(data_dir=ready_db._config.data_dir)
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    assert mgr2.status == "ready"


@pytest.mark.asyncio
async def test_checksum_mismatch_rejected(ready_db):
    """Tampered stored checksum raises MigrationError."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "UPDATE sovereign_schema_migrations SET checksum='tampered_checksum' WHERE version=1"
        )
        conn.execute("COMMIT")

    engine = MigrationEngine(ready_db._config.db_path)
    from sovereign_backend.database.connection import open_connection as oc
    with oc(ready_db._config.db_path) as conn:
        with pytest.raises(MigrationError) as exc_info:
            engine.verify_existing_checksums(conn)
    assert exc_info.value.code == "database_migration_checksum_mismatch"


def test_migration_checksum_is_deterministic():
    from sovereign_backend.database.migration_definitions.v0001_initial import (
        MIGRATION_V0001, _checksum, _SQL,
    )
    assert MIGRATION_V0001.checksum == _checksum(_SQL)
    # Calling twice gives same result
    assert _checksum(_SQL) == _checksum(_SQL)
