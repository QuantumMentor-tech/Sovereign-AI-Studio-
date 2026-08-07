"""Migration ordering tests — Step 25."""
import pytest
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


def test_migrations_are_sorted_by_version():
    versions = [m.version for m in ALL_MIGRATIONS]
    assert versions == sorted(versions)


def test_no_duplicate_versions():
    versions = [m.version for m in ALL_MIGRATIONS]
    assert len(versions) == len(set(versions))


def test_versions_start_at_1():
    assert min(m.version for m in ALL_MIGRATIONS) == 1


def test_latest_version_matches_max():
    assert LATEST_VERSION == max(m.version for m in ALL_MIGRATIONS)


def test_each_migration_has_required_fields():
    for m in ALL_MIGRATIONS:
        assert isinstance(m.version, int) and m.version > 0
        assert isinstance(m.name, str) and m.name
        assert isinstance(m.checksum, str) and len(m.checksum) == 64  # SHA-256 hex
        assert callable(m.apply)


def test_migration_v1_name():
    from sovereign_backend.database.migration_definitions.v0001_initial import MIGRATION_V0001
    assert MIGRATION_V0001.name == "initial-system-schema"
    assert MIGRATION_V0001.version == 1
