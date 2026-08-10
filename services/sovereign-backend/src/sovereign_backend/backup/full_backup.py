"""
Full backup service — Step 30.
Uses SQLite online backup API. No direct file copy. No WAL/SHM included.
"""
from __future__ import annotations
import json
import logging
import os
import sqlite3
import tempfile
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.backup.archive_safety import ArchiveSafetyError, validate_backup_archive
from sovereign_backend.backup.checksums import (
    sha256_file, sha256_bytes, short_checksum, ChecksumError,
)
from sovereign_backend.backup.manifest import (
    build_backup_manifest, parse_backup_manifest, ManifestError,
    BACKUP_FORMAT, BACKUP_FORMAT_VERSION,
)
from sovereign_backend.backup.models import BackupSummary, BackupValidationResult
from sovereign_backend.backup.recovery_history import RecoveryHistoryManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION, MigrationEngine

__all__ = ["FullBackupService", "BackupError"]

logger = logging.getLogger(__name__)

_DB_ENTRY = "database/sovereign.sqlite3"
_MANIFEST_ENTRY = "manifest.json"
_CHECKSUMS_ENTRY = "checksums.json"


class BackupError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _online_backup(source_path: Path, dest_path: Path) -> None:
    """Use SQLite online backup API to copy source → dest."""
    src = sqlite3.connect(str(source_path))
    dst = sqlite3.connect(str(dest_path))
    try:
        src.backup(dst, pages=100)
    finally:
        dst.close()
        src.close()


def _quick_check(db_path: Path) -> bool:
    try:
        conn = sqlite3.connect(str(db_path))
        row = conn.execute("PRAGMA quick_check").fetchone()
        conn.close()
        return row and str(row[0]).strip().lower() == "ok"
    except Exception:
        return False


class FullBackupService:
    """Creates, validates, and records full database backups."""

    def __init__(
        self,
        db_path: Path,
        data_dir: Path,
        busy_timeout_ms: int = 5000,
    ) -> None:
        self._db_path = db_path
        self._data_dir = data_dir
        self._busy_timeout_ms = busy_timeout_ms
        self._history = RecoveryHistoryManager(db_path, busy_timeout_ms)

    def create_backup(
        self,
        output_path: Path,
        overwrite_confirmed: bool = False,
    ) -> BackupSummary:
        """
        Create a full backup at output_path.
        Uses online backup API. Writes to a temp file, then replaces atomically.
        Never exposes output_path in the returned summary.
        """
        if output_path.exists() and not overwrite_confirmed:
            raise BackupError(
                "backup_output_exists",
                "Output file already exists. Confirm overwrite to proceed.",
            )

        backup_id = str(uuid.uuid4())
        self._history.record_backup_start(backup_id, LATEST_VERSION)

        tmp_staged_db: Path | None = None
        tmp_archive: Path | None = None
        try:
            # Stage database via online backup API
            with tempfile.NamedTemporaryFile(
                suffix=".staged.sqlite3",
                dir=self._data_dir,
                delete=False,
            ) as tf:
                tmp_staged_db = Path(tf.name)

            _online_backup(self._db_path, tmp_staged_db)

            # Quick check staged DB
            if not _quick_check(tmp_staged_db):
                raise BackupError("backup_integrity_failed",
                                  "Staged database failed quick check.")

            # Compute checksum of staged DB
            db_checksum = sha256_file(tmp_staged_db)
            db_size = tmp_staged_db.stat().st_size

            # Get schema fingerprint from staged DB
            fp = _get_staged_fingerprint(tmp_staged_db)
            fp_short = fp[:12] if fp else "0" * 12

            # Build manifest
            manifest_dict = build_backup_manifest(
                backup_id=backup_id,
                database_schema_version=LATEST_VERSION,
                schema_fingerprint=fp or "0" * 64,
                database_checksum=db_checksum,
                database_size_bytes=db_size,
            )
            manifest_bytes = json.dumps(manifest_dict, indent=2).encode("utf-8")

            # Build checksums
            manifest_checksum = sha256_bytes(manifest_bytes)
            checksums_dict = {
                "manifest_checksum": manifest_checksum,
                "database_checksum": db_checksum,
            }
            checksums_bytes = json.dumps(checksums_dict, indent=2).encode("utf-8")

            # Write ZIP to temp file
            with tempfile.NamedTemporaryFile(
                suffix=".sovbackup.tmp",
                dir=output_path.parent if output_path.parent.exists() else self._data_dir,
                delete=False,
            ) as tf:
                tmp_archive = Path(tf.name)

            with zipfile.ZipFile(tmp_archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(_MANIFEST_ENTRY, manifest_bytes)
                zf.write(tmp_staged_db, _DB_ENTRY)
                zf.writestr(_CHECKSUMS_ENTRY, checksums_bytes)

            # Verify the archive we just wrote
            validate_backup_archive(tmp_archive)

            # Atomic replace
            archive_size = tmp_archive.stat().st_size
            if output_path.exists() and overwrite_confirmed:
                prev_path = Path(str(output_path) + ".prev-backup")
                try:
                    os.replace(output_path, prev_path)
                except OSError:
                    pass
            os.replace(tmp_archive, output_path)
            tmp_archive = None  # replaced — don't delete

            # Clean up previous backup file if it exists
            prev_path = Path(str(output_path) + ".prev-backup")
            if prev_path.exists():
                try:
                    prev_path.unlink()
                except OSError:
                    pass

            # Record success
            self._history.record_backup_complete(
                backup_id, archive_size, short_checksum(db_checksum)
            )
            logger.info(
                '{"event": "backup_created", "backup_id": "%s", "schema_version": %d}',
                backup_id, LATEST_VERSION,
            )

            return BackupSummary(
                backup_id=backup_id,
                backup_kind="full-database",
                format_version=BACKUP_FORMAT_VERSION,
                database_schema_version=LATEST_VERSION,
                schema_fingerprint_short=fp_short,
                database_size_bytes=db_size,
                archive_size_bytes=archive_size,
                created_at=manifest_dict["created_at"],
                status="completed",
            )

        except (BackupError, ArchiveSafetyError, ChecksumError):
            self._history.record_backup_failed(backup_id, "backup_creation_error")
            raise
        except Exception as exc:
            code = "backup_creation_error"
            self._history.record_backup_failed(backup_id, code)
            logger.error('{"event": "backup_failed", "error_type": "%s"}', type(exc).__name__)
            raise BackupError(code, "Backup creation failed.") from exc
        finally:
            if tmp_staged_db and tmp_staged_db.exists():
                try:
                    tmp_staged_db.unlink()
                except OSError:
                    pass
            if tmp_archive and tmp_archive.exists():
                try:
                    tmp_archive.unlink()
                except OSError:
                    pass

    def validate_backup(self, backup_path: Path) -> BackupValidationResult:
        """Validate a backup archive. Read-only. Does not modify the database."""
        try:
            validate_backup_archive(backup_path)
        except ArchiveSafetyError as exc:
            return BackupValidationResult(valid=False, error_code=exc.code,
                                          error_detail=exc.safe_message)

        try:
            with zipfile.ZipFile(backup_path, "r") as zf:
                from sovereign_backend.backup.archive_safety import safe_read_entry
                manifest_bytes = safe_read_entry(zf, _MANIFEST_ENTRY)
                checksums_bytes = safe_read_entry(zf, _CHECKSUMS_ENTRY)
        except ArchiveSafetyError as exc:
            return BackupValidationResult(valid=False, error_code=exc.code,
                                          error_detail=exc.safe_message)
        except Exception:
            return BackupValidationResult(valid=False, error_code="archive_read_error",
                                          error_detail="Could not read archive entries.")

        try:
            manifest = parse_backup_manifest(manifest_bytes)
        except ManifestError as exc:
            return BackupValidationResult(valid=False, error_code=exc.code,
                                          error_detail=exc.safe_message)

        try:
            checksums = json.loads(checksums_bytes)
        except Exception:
            return BackupValidationResult(valid=False, error_code="checksums_invalid",
                                          error_detail="Checksums file is not valid JSON.")

        # Verify manifest checksum
        manifest_ck = sha256_bytes(manifest_bytes)
        if manifest_ck != checksums.get("manifest_checksum", ""):
            return BackupValidationResult(valid=False,
                                          error_code="backup_checksum_mismatch",
                                          error_detail="Manifest checksum mismatch.")

        # Schema version check
        schema_version = manifest.get("database_schema_version", 0)
        compat = schema_version <= LATEST_VERSION
        pending_count = max(0, schema_version - LATEST_VERSION) if compat else 0

        fp = manifest.get("schema_fingerprint", "")
        fp_short = fp[:12] if fp else ""

        return BackupValidationResult(
            valid=True,
            backup_id=manifest.get("backup_id"),
            backup_kind=manifest.get("backup_kind"),
            format_version=manifest.get("format_version"),
            database_schema_version=schema_version,
            schema_fingerprint_short=fp_short,
            created_at=manifest.get("created_at"),
            database_size_bytes=manifest.get("database_size_bytes"),
            migration_compatible=compat,
            pending_migration_count=pending_count,
        )


def _get_staged_fingerprint(db_path: Path) -> str | None:
    """Get schema fingerprint from a staged SQLite database."""
    try:
        from sovereign_backend.database.schema_fingerprint import compute_fingerprint_from_db
        return compute_fingerprint_from_db(db_path)
    except Exception:
        return None
