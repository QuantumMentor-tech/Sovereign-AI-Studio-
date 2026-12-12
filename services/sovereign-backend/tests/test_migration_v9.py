"""Migration v9 tests — Step 34."""
import pytest
from sovereign_backend.database.migration_definitions.v0009_quantization_model_profiles import MIGRATION_V0009
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_9():
    assert LATEST_VERSION == 25  # updated in Step 53


def test_all_migrations_has_9():
    assert len(ALL_MIGRATIONS) == 25  # updated in Step 53


def test_v0009_version():
    assert MIGRATION_V0009.version == 9


def test_v0009_name():
    assert MIGRATION_V0009.name == "quantization-and-model-profiles"


def test_v0009_checksum_matches_sql():
    import hashlib
    from sovereign_backend.database.migration_definitions.v0009_quantization_model_profiles import _SQL
    assert MIGRATION_V0009.checksum == hashlib.sha256(_SQL.strip().encode()).hexdigest()


def test_v0009_creates_all_tables():
    from sovereign_backend.database.migration_definitions.v0009_quantization_model_profiles import _SQL
    for tbl in ("sovereign_model_families", "sovereign_model_variants",
                "sovereign_model_profiles", "sovereign_model_profile_recommendations"):
        assert tbl in _SQL, f"Missing: {tbl}"


@pytest.mark.asyncio
async def test_v0009_tables_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(mgr._config.db_path) as conn:
        for tbl in ("sovereign_model_families", "sovereign_model_variants",
                    "sovereign_model_profiles", "sovereign_model_profile_recommendations"):
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tbl,)
            ).fetchone()
            assert row is not None, f"Missing table: {tbl}"
    assert mgr.schema_version == 25  # updated in Step 53
