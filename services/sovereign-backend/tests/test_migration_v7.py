"""Migration v7 tests — Step 32."""
import pytest
from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import MIGRATION_V0007
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_7():
    assert LATEST_VERSION == 20  # updated in Step 48


def test_all_migrations_has_7_entries():
    assert len(ALL_MIGRATIONS) == 20  # updated in Step 48


def test_v0007_version_is_7():
    assert MIGRATION_V0007.version == 7


def test_v0007_name():
    assert MIGRATION_V0007.name == "local-model-discovery"


def test_v0007_risk_is_additive():
    assert MIGRATION_V0007.risk_classification == "additive"


def test_v0007_no_backup_required():
    assert MIGRATION_V0007.requires_backup is False


def test_v0007_checksum_valid():
    ck = MIGRATION_V0007.checksum
    assert len(ck) == 64
    assert all(c in "0123456789abcdef" for c in ck)


def test_v0007_checksum_matches_sql():
    import hashlib
    from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import _SQL
    expected = hashlib.sha256(_SQL.strip().encode("utf-8")).hexdigest()
    assert MIGRATION_V0007.checksum == expected


def test_v0007_creates_discovery_runs():
    from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import _SQL
    assert "sovereign_model_discovery_runs" in _SQL


def test_v0007_creates_discovery_candidates():
    from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import _SQL
    assert "sovereign_model_discovery_candidates" in _SQL


def test_v0007_creates_model_sources():
    from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import _SQL
    assert "sovereign_model_sources" in _SQL


def test_v0007_creates_model_metadata():
    from sovereign_backend.database.migration_definitions.v0007_local_model_discovery import _SQL
    assert "sovereign_model_metadata" in _SQL


@pytest.mark.asyncio
async def test_v0007_applied_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(mgr._config.db_path) as conn:
        for tbl in ("sovereign_model_discovery_runs", "sovereign_model_discovery_candidates",
                    "sovereign_model_sources", "sovereign_model_metadata"):
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tbl,)
            ).fetchone()
            assert row is not None, f"Table missing: {tbl}"


@pytest.mark.asyncio
async def test_schema_version_is_7_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    assert mgr.schema_version == 20  # updated in Step 48
