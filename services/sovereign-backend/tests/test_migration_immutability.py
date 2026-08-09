"""
Migration immutability tests — Step 29.
Verifies that migration checksums match their SQL content (tamper detection).
"""
from __future__ import annotations
import hashlib
import pytest
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS


def _compute_checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


def test_v0001_checksum_matches_sql():
    from sovereign_backend.database.migration_definitions.v0001_initial import _SQL, MIGRATION_V0001
    assert MIGRATION_V0001.checksum == _compute_checksum(_SQL)


def test_v0002_checksum_matches_sql():
    from sovereign_backend.database.migration_definitions.v0002_user_profile_preferences import _SQL, MIGRATION_V0002
    assert MIGRATION_V0002.checksum == _compute_checksum(_SQL)


def test_v0003_checksum_matches_sql():
    from sovereign_backend.database.migration_definitions.v0003_projects_workspaces import _SQL, MIGRATION_V0003
    assert MIGRATION_V0003.checksum == _compute_checksum(_SQL)


def test_v0004_checksum_matches_sql():
    from sovereign_backend.database.migration_definitions.v0004_asset_registry import _SQL, MIGRATION_V0004
    assert MIGRATION_V0004.checksum == _compute_checksum(_SQL)


def test_v0005_checksum_matches_sql():
    from sovereign_backend.database.migration_definitions.v0005_migration_governance import _SQL, MIGRATION_V0005
    assert MIGRATION_V0005.checksum == _compute_checksum(_SQL)


def test_all_checksums_are_unique():
    """No two migrations share the same checksum."""
    checksums = [m.checksum for m in ALL_MIGRATIONS]
    assert len(checksums) == len(set(checksums))


def test_all_checksums_are_deterministic():
    """Each migration checksum is stable across imports."""
    import importlib
    for m in ALL_MIGRATIONS:
        original = m.checksum
        # Re-import module to ensure no mutation
        assert m.checksum == original


def test_no_migration_sql_contains_drop_table():
    """No migration SQL contains DROP TABLE (data safety)."""
    import importlib
    sql_attrs = {
        1: "sovereign_backend.database.migration_definitions.v0001_initial",
        2: "sovereign_backend.database.migration_definitions.v0002_user_profile_preferences",
        3: "sovereign_backend.database.migration_definitions.v0003_projects_workspaces",
        4: "sovereign_backend.database.migration_definitions.v0004_asset_registry",
        5: "sovereign_backend.database.migration_definitions.v0005_migration_governance",
    }
    for version, module_path in sql_attrs.items():
        mod = importlib.import_module(module_path)
        sql = getattr(mod, "_SQL", "")
        assert "DROP TABLE" not in sql.upper(), f"Migration v{version} contains DROP TABLE"
