"""Migration v8 tests — Step 33."""
import pytest
from sovereign_backend.database.migration_definitions.v0008_local_runtime_adapters import MIGRATION_V0008
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_8():
    assert LATEST_VERSION == 10  # updated in Step 35


def test_all_migrations_has_8():
    assert len(ALL_MIGRATIONS) == 10  # updated in Step 35


def test_v0008_version_is_8():
    assert MIGRATION_V0008.version == 8


def test_v0008_name():
    assert MIGRATION_V0008.name == "local-runtime-adapters"


def test_v0008_risk_additive():
    assert MIGRATION_V0008.risk_classification == "additive"


def test_v0008_no_backup_required():
    assert MIGRATION_V0008.requires_backup is False


def test_v0008_checksum_valid():
    ck = MIGRATION_V0008.checksum
    assert len(ck) == 64


def test_v0008_checksum_matches_sql():
    import hashlib
    from sovereign_backend.database.migration_definitions.v0008_local_runtime_adapters import _SQL
    assert MIGRATION_V0008.checksum == hashlib.sha256(_SQL.strip().encode()).hexdigest()


def test_v0008_creates_runtime_adapters():
    from sovereign_backend.database.migration_definitions.v0008_local_runtime_adapters import _SQL
    assert "sovereign_runtime_adapters" in _SQL


def test_v0008_creates_model_runtime_bindings():
    from sovereign_backend.database.migration_definitions.v0008_local_runtime_adapters import _SQL
    assert "sovereign_model_runtime_bindings" in _SQL


@pytest.mark.asyncio
async def test_v0008_tables_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(mgr._config.db_path) as conn:
        for tbl in ("sovereign_runtime_adapters", "sovereign_model_runtime_bindings"):
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tbl,)
            ).fetchone()
            assert row is not None, f"Missing: {tbl}"


@pytest.mark.asyncio
async def test_schema_version_8_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    assert mgr.schema_version == 10  # updated in Step 35
