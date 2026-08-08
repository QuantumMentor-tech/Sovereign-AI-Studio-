"""Initial migration tests — Step 25."""
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.fixture
def db_config(tmp_path) -> DatabaseConfig:
    return DatabaseConfig(data_dir=tmp_path)


@pytest.fixture
async def db_manager(db_config) -> DatabaseManager:
    mgr = DatabaseManager(db_config)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_fresh_bootstrap_creates_database(db_config):
    mgr = DatabaseManager(db_config)
    assert not db_config.db_path.exists()
    await mgr.initialize()
    assert db_config.db_path.exists()


@pytest.mark.asyncio
async def test_migration_row_recorded(db_manager):
    from sovereign_backend.database.connection import open_connection
    with open_connection(db_manager._config.db_path) as conn:
        row = conn.execute(
            "SELECT version, name, checksum FROM sovereign_schema_migrations WHERE version = 1"
        ).fetchone()
    assert row is not None
    assert row["version"] == 1
    assert row["name"] == "initial-system-schema"


@pytest.mark.asyncio
async def test_checksum_matches_definition(db_manager):
    from sovereign_backend.database.connection import open_connection
    from sovereign_backend.database.migration_definitions.v0001_initial import MIGRATION_V0001
    with open_connection(db_manager._config.db_path) as conn:
        row = conn.execute(
            "SELECT checksum FROM sovereign_schema_migrations WHERE version = 1"
        ).fetchone()
    assert row["checksum"] == MIGRATION_V0001.checksum


@pytest.mark.asyncio
async def test_metadata_created(db_manager):
    db_id = db_manager.get_metadata("database_id")
    created_at = db_manager.get_metadata("created_at")
    schema_version = db_manager.get_metadata("schema_version")
    assert db_id is not None
    assert created_at is not None
    # schema_version metadata is set during bootstrap — reflects initial bootstrap version
    assert schema_version is not None


@pytest.mark.asyncio
async def test_database_id_is_valid_uuid(db_manager):
    import uuid
    db_id = db_manager.get_metadata("database_id")
    parsed = uuid.UUID(db_id)
    assert parsed.version == 4


@pytest.mark.asyncio
async def test_schema_version_is_one(db_manager):
    # As of Step 26, LATEST_VERSION is 2 — migration v2 is applied on fresh bootstrap
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert db_manager.schema_version == LATEST_VERSION


@pytest.mark.asyncio
async def test_status_is_ready(db_manager):
    assert db_manager.status == "ready"


@pytest.mark.asyncio
async def test_no_domain_tables_created(db_manager):
    """Initial schema system tables exist. Step 26 adds profile/preferences tables."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(db_manager._config.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    tables = {r[0] for r in rows}
    # System tables must always exist
    assert "sovereign_schema_migrations" in tables
    assert "sovereign_database_metadata" in tables
    # Step 26 domain tables are now allowed
    # Verify no job/conversation/secret tables exist
    for bad in ("jobs", "job_events", "conversations", "users", "projects", "workspaces"):
        assert bad not in tables, f"Unexpected table: {bad}"
