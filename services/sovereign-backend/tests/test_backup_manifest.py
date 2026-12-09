"""Backup and export manifest tests — Step 30."""
import json
import pytest
from sovereign_backend.backup.manifest import (
    build_backup_manifest, parse_backup_manifest,
    build_export_manifest, parse_export_manifest,
    BACKUP_FORMAT, BACKUP_FORMAT_VERSION, EXPORT_FORMAT, EXPORT_FORMAT_VERSION,
    ManifestError,
)


def test_backup_manifest_has_required_fields():
    m = build_backup_manifest(
        backup_id="test-id", database_schema_version=9,
        schema_fingerprint="a" * 64, database_checksum="b" * 64,
        database_size_bytes=1024,
    )
    assert m["format"] == BACKUP_FORMAT
    assert m["format_version"] == BACKUP_FORMAT_VERSION
    assert m["backup_kind"] == "full-database"
    assert m["backup_id"] == "test-id"
    assert m["database_schema_version"] == 9  # updated in Step 34
    assert "created_at" in m
    assert "application_version" in m


def test_backup_manifest_no_path():
    m = build_backup_manifest(
        backup_id="x", database_schema_version=6,
        schema_fingerprint="a" * 64, database_checksum="b" * 64,
        database_size_bytes=100,
    )
    serialized = json.dumps(m)
    assert "path" not in serialized.lower()
    assert "dir" not in serialized.lower()


def test_parse_backup_manifest_roundtrip():
    m = build_backup_manifest(
        backup_id="abc", database_schema_version=9,
        schema_fingerprint="c" * 64, database_checksum="d" * 64,
        database_size_bytes=500,
    )
    parsed = parse_backup_manifest(json.dumps(m))
    assert parsed["backup_id"] == "abc"
    assert parsed["database_schema_version"] == 9  # updated in Step 34


def test_parse_backup_manifest_wrong_format():
    m = build_backup_manifest(
        backup_id="x", database_schema_version=6,
        schema_fingerprint="a" * 64, database_checksum="b" * 64,
        database_size_bytes=100,
    )
    m["format"] = "wrong-format"
    with pytest.raises(ManifestError) as exc:
        parse_backup_manifest(json.dumps(m))
    assert "format" in exc.value.code


def test_parse_backup_manifest_missing_fields():
    with pytest.raises(ManifestError) as exc:
        parse_backup_manifest(json.dumps({"format": BACKUP_FORMAT}))
    assert "missing" in exc.value.code


def test_parse_backup_manifest_invalid_json():
    with pytest.raises(ManifestError) as exc:
        parse_backup_manifest(b"not json {{{")
    assert "json" in exc.value.code


def test_export_manifest_has_required_fields():
    m = build_export_manifest(
        export_id="exp-1", source_schema_version=9,
        record_counts={"projects": 2}, data_checksums={"data/profile.json": "e" * 64},
    )
    assert m["format"] == EXPORT_FORMAT
    assert m["format_version"] == EXPORT_FORMAT_VERSION
    assert m["export_id"] == "exp-1"
    assert m["source_schema_version"] == 9  # updated in Step 34


def test_export_manifest_no_source_db_identity():
    m = build_export_manifest(
        export_id="x", source_schema_version=9,
        record_counts={}, data_checksums={},
    )
    serialized = json.dumps(m)
    assert "database_id" not in serialized
    assert "db_path" not in serialized
    assert "source_path" not in serialized


def test_parse_export_manifest_wrong_format():
    m = build_export_manifest(
        export_id="y", source_schema_version=9,
        record_counts={}, data_checksums={},
    )
    m["format"] = "bad"
    with pytest.raises(ManifestError):
        parse_export_manifest(json.dumps(m))
