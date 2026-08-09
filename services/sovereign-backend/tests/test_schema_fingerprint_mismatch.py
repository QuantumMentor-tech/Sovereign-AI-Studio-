"""
Schema fingerprint mismatch tests — Step 29.
Verifies fingerprint changes when migration set changes.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.schema_fingerprint import compute_fingerprint_from_db, compute_fingerprint


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_fingerprint_changes_after_migration_removed(ready_db):
    """Fingerprint changes when a migration record is removed."""
    fp_before = compute_fingerprint_from_db(ready_db._config.db_path)

    from sovereign_backend.database.connection import open_connection
    with open_connection(ready_db._config.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute("DELETE FROM sovereign_schema_migrations WHERE version=5")
        conn.execute("COMMIT")

    fp_after = compute_fingerprint_from_db(ready_db._config.db_path)
    assert fp_before != fp_after


@pytest.mark.asyncio
async def test_fingerprint_stable_across_db_reopen(ready_db):
    """Fingerprint is identical after closing and reopening the database."""
    fp1 = compute_fingerprint_from_db(ready_db._config.db_path)

    cfg2 = DatabaseConfig(data_dir=ready_db._config.data_dir)
    mgr2 = DatabaseManager(cfg2)
    await mgr2.initialize()

    fp2 = compute_fingerprint_from_db(ready_db._config.db_path)
    assert fp1 == fp2


def test_fingerprint_sensitive_to_schema_version():
    """Same migration set but different schema_version produces different fingerprint."""
    fp1 = compute_fingerprint([1, 2], ["a", "b"], ["x", "y"], 2)
    fp2 = compute_fingerprint([1, 2], ["a", "b"], ["x", "y"], 3)
    assert fp1 != fp2


def test_fingerprint_sensitive_to_checksum():
    """Changing one checksum changes the fingerprint."""
    fp1 = compute_fingerprint([1], ["init"], ["original_checksum"], 1)
    fp2 = compute_fingerprint([1], ["init"], ["modified_checksum"], 1)
    assert fp1 != fp2


def test_fingerprint_sensitive_to_name():
    """Changing one migration name changes the fingerprint."""
    fp1 = compute_fingerprint([1], ["original-name"], ["checksum"], 1)
    fp2 = compute_fingerprint([1], ["changed-name"], ["checksum"], 1)
    assert fp1 != fp2


@pytest.mark.asyncio
async def test_schema_state_fingerprint_matches_db_fingerprint(ready_db):
    """Fingerprint stored in schema_state matches computed from DB."""
    from sovereign_backend.database.schema_state import SchemaStateManager
    state_mgr = SchemaStateManager(ready_db._config.db_path)
    state = state_mgr.get_state()
    computed = compute_fingerprint_from_db(ready_db._config.db_path)
    assert state["schema_fingerprint"] == computed
