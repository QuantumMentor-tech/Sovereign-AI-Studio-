"""
Schema future version tests — Step 29.
Verifies that a database with a schema version newer than supported is rejected.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import MigrationEngine, MigrationError, LATEST_VERSION
from sovereign_backend.database.migration_planner import MigrationPlanner


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_engine_rejects_future_schema(ready_db):
    """MigrationEngine.validate_and_migrate raises for future schema."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (9999, 'future', 'fff', '2099-01-01T00:00:00+00:00', '99.0.0')"
        )
        conn.execute("COMMIT")

    engine = MigrationEngine(ready_db._config.db_path)
    with pytest.raises(MigrationError) as exc_info:
        engine.validate_and_migrate(auto_apply=False)
    assert exc_info.value.code == "database_schema_too_new"


@pytest.mark.asyncio
async def test_planner_returns_incompatible_for_future_schema(ready_db):
    """MigrationPlanner returns plan_state=incompatible for future schema."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (9999, 'future', 'fff', '2099-01-01T00:00:00+00:00', '99.0.0')"
        )
        conn.execute("COMMIT")

    planner = MigrationPlanner(ready_db._config.db_path)
    plan = planner.build_plan()
    assert plan.plan_state == "incompatible"
    assert len(plan.blocking_reasons) > 0


@pytest.mark.asyncio
async def test_schema_status_incompatible_for_future_schema(ready_db):
    """build_schema_status returns schema_compatible=False for future schema."""
    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO sovereign_schema_migrations (version, name, checksum, applied_at, application_version) "
            "VALUES (9999, 'future', 'fff', '2099-01-01T00:00:00+00:00', '99.0.0')"
        )
        conn.execute("COMMIT")

    planner = MigrationPlanner(ready_db._config.db_path)
    status = planner.build_schema_status()
    assert status.schema_compatible is False
    assert status.migration_status == "incompatible"


def test_latest_version_is_5():
    """LATEST_VERSION constant is 5 after Step 29."""
    assert LATEST_VERSION == 24  # updated in Step 52


def test_minimum_supported_version_is_1():
    """MINIMUM_SUPPORTED_VERSION is 1."""
    from sovereign_backend.database.migrations import MINIMUM_SUPPORTED_VERSION
    assert MINIMUM_SUPPORTED_VERSION == 1
