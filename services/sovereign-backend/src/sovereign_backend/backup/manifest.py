"""
Backup and export manifest builders — Step 30.
No paths, no tokens, no secrets.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.version import BACKEND_VERSION

__all__ = [
    "build_backup_manifest", "parse_backup_manifest",
    "build_export_manifest", "parse_export_manifest",
    "BACKUP_FORMAT", "BACKUP_FORMAT_VERSION", "BACKUP_KIND",
    "EXPORT_FORMAT", "EXPORT_FORMAT_VERSION",
    "ManifestError",
]

BACKUP_FORMAT = "sovereign-full-backup"
BACKUP_FORMAT_VERSION = "1.0"
BACKUP_KIND = "full-database"
EXPORT_FORMAT = "sovereign-portable-export"
EXPORT_FORMAT_VERSION = "1.0"


class ManifestError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_backup_manifest(
    *,
    backup_id: str,
    database_schema_version: int,
    schema_fingerprint: str,
    database_checksum: str,
    database_size_bytes: int,
) -> dict[str, Any]:
    return {
        "format": BACKUP_FORMAT,
        "format_version": BACKUP_FORMAT_VERSION,
        "backup_kind": BACKUP_KIND,
        "backup_id": backup_id,
        "created_at": _now_iso(),
        "application_version": BACKEND_VERSION,
        "database_schema_version": database_schema_version,
        "schema_fingerprint": schema_fingerprint,
        "database_checksum": database_checksum,
        "database_size_bytes": database_size_bytes,
    }


def parse_backup_manifest(data: bytes | str) -> dict[str, Any]:
    """Parse and validate a backup manifest JSON. Raises ManifestError on any issue."""
    try:
        obj = json.loads(data)
    except Exception:
        raise ManifestError("backup_manifest_invalid_json", "Backup manifest is not valid JSON.")
    if not isinstance(obj, dict):
        raise ManifestError("backup_manifest_invalid", "Backup manifest must be a JSON object.")
    required = {
        "format", "format_version", "backup_kind", "backup_id",
        "created_at", "database_schema_version", "database_checksum", "database_size_bytes",
    }
    missing = required - obj.keys()
    if missing:
        raise ManifestError("backup_manifest_missing_fields", f"Missing fields: {sorted(missing)}")
    if obj["format"] != BACKUP_FORMAT:
        raise ManifestError("backup_manifest_wrong_format", f"Unknown format: {obj['format']!r}")
    if obj["format_version"] != BACKUP_FORMAT_VERSION:
        raise ManifestError("backup_manifest_unsupported_version",
                            f"Unsupported format version: {obj['format_version']!r}")
    if obj["backup_kind"] != BACKUP_KIND:
        raise ManifestError("backup_manifest_wrong_kind", f"Unknown backup kind: {obj['backup_kind']!r}")
    if not isinstance(obj["database_schema_version"], int) or obj["database_schema_version"] < 1:
        raise ManifestError("backup_manifest_invalid_schema_version", "Invalid schema version.")
    return obj


def build_export_manifest(
    *,
    export_id: str,
    source_schema_version: int,
    record_counts: dict[str, int],
    data_checksums: dict[str, str],
) -> dict[str, Any]:
    return {
        "format": EXPORT_FORMAT,
        "format_version": EXPORT_FORMAT_VERSION,
        "export_id": export_id,
        "created_at": _now_iso(),
        "application_version": BACKEND_VERSION,
        "source_schema_version": source_schema_version,
        "record_counts": record_counts,
        "data_checksums": data_checksums,
    }


def parse_export_manifest(data: bytes | str) -> dict[str, Any]:
    """Parse and validate an export manifest JSON."""
    try:
        obj = json.loads(data)
    except Exception:
        raise ManifestError("export_manifest_invalid_json", "Export manifest is not valid JSON.")
    if not isinstance(obj, dict):
        raise ManifestError("export_manifest_invalid", "Export manifest must be a JSON object.")
    required = {
        "format", "format_version", "export_id",
        "created_at", "source_schema_version", "record_counts", "data_checksums",
    }
    missing = required - obj.keys()
    if missing:
        raise ManifestError("export_manifest_missing_fields", f"Missing fields: {sorted(missing)}")
    if obj["format"] != EXPORT_FORMAT:
        raise ManifestError("export_manifest_wrong_format", f"Unknown format: {obj['format']!r}")
    if obj["format_version"] != EXPORT_FORMAT_VERSION:
        raise ManifestError("export_manifest_unsupported_version",
                            f"Unsupported format version: {obj['format_version']!r}")
    if not isinstance(obj["source_schema_version"], int) or obj["source_schema_version"] < 1:
        raise ManifestError("export_manifest_invalid_schema_version", "Invalid schema version.")
    return obj
