"""
Restore validation — Step 30.
Validates a .sovbackup archive before any restore operation.
"""
from __future__ import annotations
import json
import logging
import sqlite3
import zipfile
from pathlib import Path

from sovereign_backend.backup.archive_safety import (
    validate_backup_archive, safe_read_entry, ArchiveSafetyError,
)
from sovereign_backend.backup.checksums import sha256_bytes, ChecksumError
from sovereign_backend.backup.manifest import parse_backup_manifest, ManifestError
from sovereign_backend.backup.models import RestoreValidationResult
from sovereign_backend.database.migrations import LATEST_VERSION

__all__ = ["RestoreValidator", "RestoreValidationError"]

logger = logging.getLogger(__name__)

_MANIFEST_ENTRY = "manifest.json"
_CHECKSUMS_ENTRY = "checksums.json"
_DB_ENTRY = "database/sovereign.sqlite3"


class RestoreValidationError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


class RestoreValidator:
    """Validates a backup archive before restore. Read-only."""

    def validate(self, backup_path: Path) -> RestoreValidationResult:
        """Full validation pipeline. Returns result — never raises for normal failures."""
        # 1. Archive structure
        try:
            validate_backup_archive(backup_path)
        except ArchiveSafetyError as exc:
            return RestoreValidationResult(valid=False, error_code=exc.code,
                                           error_detail=exc.safe_message)

        # 2. Read critical entries
        try:
            with zipfile.ZipFile(backup_path, "r") as zf:
                manifest_bytes = safe_read_entry(zf, _MANIFEST_ENTRY)
                checksums_bytes = safe_read_entry(zf, _CHECKSUMS_ENTRY)
        except ArchiveSafetyError as exc:
            return RestoreValidationResult(valid=False, error_code=exc.code,
                                           error_detail=exc.safe_message)
        except Exception:
            return RestoreValidationResult(valid=False, error_code="archive_read_error",
                                           error_detail="Could not read archive entries.")

        # 3. Parse manifest
        try:
            manifest = parse_backup_manifest(manifest_bytes)
        except ManifestError as exc:
            return RestoreValidationResult(valid=False, error_code=exc.code,
                                           error_detail=exc.safe_message)

        # 4. Parse checksums
        try:
            checksums = json.loads(checksums_bytes)
        except Exception:
            return RestoreValidationResult(valid=False, error_code="checksums_invalid",
                                           error_detail="Checksums file is not valid JSON.")

        # 5. Manifest checksum
        actual_mf = sha256_bytes(manifest_bytes)
        if actual_mf != checksums.get("manifest_checksum", ""):
            return RestoreValidationResult(valid=False,
                                           error_code="backup_checksum_mismatch",
                                           error_detail="Manifest checksum mismatch.")

        schema_version = manifest.get("database_schema_version", 0)
        db_size = manifest.get("database_size_bytes", 0)
        created_at = manifest.get("created_at", "")
        fp = manifest.get("schema_fingerprint", "")
        fp_short = fp[:12] if fp else ""

        # 6. Future schema check
        if schema_version > LATEST_VERSION:
            return RestoreValidationResult(
                valid=False,
                backup_id=manifest.get("backup_id"),
                format_version=manifest.get("format_version"),
                database_schema_version=schema_version,
                created_at=created_at,
                database_size_bytes=db_size,
                migration_compatible=False,
                error_code="backup_schema_too_new",
                error_detail=f"Backup schema v{schema_version} is newer than supported (max {LATEST_VERSION}).",
            )

        pending_count = max(0, LATEST_VERSION - schema_version)
        compat = schema_version <= LATEST_VERSION

        return RestoreValidationResult(
            valid=True,
            backup_id=manifest.get("backup_id"),
            format_version=manifest.get("format_version"),
            database_schema_version=schema_version,
            created_at=created_at,
            database_size_bytes=db_size,
            migration_compatible=compat,
            pending_migration_count=pending_count,
        )
