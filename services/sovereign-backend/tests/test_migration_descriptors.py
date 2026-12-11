"""
Migration descriptor tests — Step 29.
Verifies v0005 migration definition metadata.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.migration_definitions.v0005_migration_governance import MIGRATION_V0005
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS


def test_v0005_version_is_5():
    assert MIGRATION_V0005.version == 5


def test_v0005_name_is_migration_governance():
    assert MIGRATION_V0005.name == "migration-governance"


def test_v0005_risk_classification_is_additive():
    assert MIGRATION_V0005.risk_classification == "additive"


def test_v0005_requires_backup_is_false():
    assert MIGRATION_V0005.requires_backup is False


def test_v0005_checksum_is_64_char_hex():
    ck = MIGRATION_V0005.checksum
    assert len(ck) == 64
    assert all(c in "0123456789abcdef" for c in ck)


def test_v0005_summary_is_non_empty():
    assert len(MIGRATION_V0005.summary) > 0


def test_v0005_affected_components_includes_database():
    assert "database" in MIGRATION_V0005.affected_components


def test_all_migrations_includes_v0005():
    versions = [m.version for m in ALL_MIGRATIONS]
    assert 5 in versions


def test_all_migrations_has_5_entries():
    assert len(ALL_MIGRATIONS) == 17  # updated in Step 45


def test_all_migrations_ordered_by_version():
    versions = [m.version for m in ALL_MIGRATIONS]
    assert versions == sorted(versions)


def test_all_migration_versions_unique():
    versions = [m.version for m in ALL_MIGRATIONS]
    assert len(versions) == len(set(versions))


def test_all_migrations_have_checksums():
    for m in ALL_MIGRATIONS:
        assert len(m.checksum) == 64, f"Migration v{m.version} checksum is invalid"


def test_v0005_creates_schema_state_table():
    """v0005 SQL references sovereign_schema_state."""
    from sovereign_backend.database.migration_definitions.v0005_migration_governance import _SQL
    assert "sovereign_schema_state" in _SQL


def test_v0005_creates_migration_runs_table():
    """v0005 SQL references sovereign_migration_runs."""
    from sovereign_backend.database.migration_definitions.v0005_migration_governance import _SQL
    assert "sovereign_migration_runs" in _SQL
