"""Migration v6 tests — Step 30."""
import pytest
from sovereign_backend.database.migration_definitions.v0006_backup_recovery_history import MIGRATION_V0006
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_6():
    assert LATEST_VERSION == 8  # updated in Step 33


def test_all_migrations_has_6_entries():
    assert len(ALL_MIGRATIONS) == 8  # updated in Step 33


def test_v0006_version_is_6():
    assert MIGRATION_V0006.version == 6  # updated in Step 32


def test_v0006_name():
    assert MIGRATION_V0006.name == "backup-and-recovery-history"


def test_v0006_risk_is_additive():
    assert MIGRATION_V0006.risk_classification == "additive"


def test_v0006_no_backup_required():
    assert MIGRATION_V0006.requires_backup is False


def test_v0006_checksum_valid():
    ck = MIGRATION_V0006.checksum
    assert len(ck) == 64
    assert all(c in "0123456789abcdef" for c in ck)


def test_v0006_creates_backup_history_table():
    from sovereign_backend.database.migration_definitions.v0006_backup_recovery_history import _SQL
    assert "sovereign_backup_history" in _SQL


def test_v0006_creates_recovery_operations_table():
    from sovereign_backend.database.migration_definitions.v0006_backup_recovery_history import _SQL
    assert "sovereign_recovery_operations" in _SQL


def test_v0006_checksum_matches_sql():
    import hashlib
    from sovereign_backend.database.migration_definitions.v0006_backup_recovery_history import _SQL
    expected = hashlib.sha256(_SQL.strip().encode("utf-8")).hexdigest()
    assert MIGRATION_V0006.checksum == expected


@pytest.mark.asyncio
async def test_v0006_applied_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(mgr._config.db_path) as conn:
        bh = conn.execute("SELECT name FROM sqlite_master WHERE name='sovereign_backup_history'").fetchone()
        ro = conn.execute("SELECT name FROM sqlite_master WHERE name='sovereign_recovery_operations'").fetchone()
    assert bh is not None
    assert ro is not None


@pytest.mark.asyncio
async def test_schema_version_is_6_after_bootstrap(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    assert mgr.schema_version == 8  # updated in Step 33  # updated in Step 32
