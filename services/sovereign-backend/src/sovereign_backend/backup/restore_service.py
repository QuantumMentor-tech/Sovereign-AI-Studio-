"""
Restore coordinator — Step 30.
Full restore with mandatory safety backup, atomic swap, automatic rollback.
"""
from __future__ import annotations
import json
import logging
import os
import shutil
import sqlite3
import tempfile
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from sovereign_backend.backup.archive_safety import (
    validate_backup_archive, safe_read_entry, ArchiveSafetyError,
)
from sovereign_backend.backup.checksums import sha256_file, sha256_bytes, verify_file_checksum
from sovereign_backend.backup.full_backup import FullBackupService
from sovereign_backend.backup.manifest import parse_backup_manifest, ManifestError
from sovereign_backend.backup.models import RestoreApplyResult, RestoreValidationResult
from sovereign_backend.backup.recovery_history import RecoveryHistoryManager
from sovereign_backend.backup.restore_validation import RestoreValidator
from sovereign_backend.database.migrations import LATEST_VERSION, MigrationEngine

__all__ = ["RestoreService", "RestoreError"]

logger = logging.getLogger(__name__)

_DB_ENTRY = "database/sovereign.sqlite3"
_MANIFEST_ENTRY = "manifest.json"
_CHECKSUMS_ENTRY = "checksums.json"
_SAFETY_BACKUP_LIMIT = 3
_SAFETY_BACKUP_DIR_NAME = "sovereign-recovery-backups"


class RestoreError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _quick_check(db_path: Path) -> bool:
    try:
        conn = sqlite3.connect(str(db_path))
        row = conn.execute("PRAGMA quick_check").fetchone()
        conn.close()
        return row and str(row[0]).strip().lower() == "ok"
    except Exception:
        return False


def _checkpoint_wal(db_path: Path) -> None:
    """Checkpoint WAL mode before file operations."""
    try:
        conn = sqlite3.connect(str(db_path))
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        conn.close()
    except Exception:
        pass


def _apply_pending_migrations(staged_path: Path, busy_timeout_ms: int) -> None:
    """Apply any pending migrations on the staged database."""
    engine = MigrationEngine(staged_path, busy_timeout_ms=busy_timeout_ms)
    engine.validate_and_migrate(auto_apply=True)


def _enforce_safety_backup_limit(safety_dir: Path) -> None:
    """Keep only the most recent SAFETY_BACKUP_LIMIT safety backups."""
    try:
        backups = sorted(
            safety_dir.glob("*.sovbackup"),
            key=lambda p: p.stat().st_mtime,
        )
        while len(backups) > _SAFETY_BACKUP_LIMIT:
            oldest = backups.pop(0)
            try:
                oldest.unlink()
            except OSError:
                pass
    except Exception:
        pass


class RestoreService:
    """Orchestrates full database restore with safety backup and atomic swap."""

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
        self._validator = RestoreValidator()
        self._safety_dir = data_dir / _SAFETY_BACKUP_DIR_NAME

    def _ensure_safety_dir(self) -> None:
        self._safety_dir.mkdir(parents=True, exist_ok=True)

    def _create_safety_backup(self, operation_id: str) -> Path | None:
        """Create automatic safety backup of current database. Returns path or None."""
        try:
            self._ensure_safety_dir()
            now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            safe_name = f"safety-{now}-{operation_id[:8]}.sovbackup"
            safety_path = self._safety_dir / safe_name
            svc = FullBackupService(self._db_path, self._safety_dir, self._busy_timeout_ms)
            svc.create_backup(safety_path, overwrite_confirmed=False)
            _enforce_safety_backup_limit(self._safety_dir)
            logger.info('{"event": "safety_backup_created"}')
            return safety_path
        except Exception as exc:
            logger.error('{"event": "safety_backup_failed", "error_type": "%s"}', type(exc).__name__)
            return None

    def apply_restore(self, backup_path: Path, confirmed: bool = False) -> RestoreApplyResult:
        """
        Full restore flow:
        1. Validate backup
        2. Require confirmation
        3. Create safety backup
        4. Stage restored DB
        5. Apply pending migrations to staged copy
        6. Atomic swap
        7. Reinitialize
        8. Health verify
        9. Rollback on failure
        """
        if not confirmed:
            return RestoreApplyResult(
                success=False, operation_id="",
                error_code="restore_not_confirmed",
                error_detail="Restore requires explicit confirmation.",
            )

        # Validate
        validation = self._validator.validate(backup_path)
        if not validation.valid:
            return RestoreApplyResult(
                success=False, operation_id="",
                error_code=validation.error_code or "restore_invalid",
                error_detail=validation.error_detail,
            )

        operation_id = str(uuid.uuid4())
        self._history.record_recovery_start(
            operation_id, "full-restore",
            validation.format_version, validation.database_schema_version,
        )

        safety_created = False
        staged_path: Path | None = None
        previous_path: Path | None = None

        try:
            # Create mandatory safety backup
            safety_backup = self._create_safety_backup(operation_id)
            safety_created = safety_backup is not None
            if not safety_created:
                self._history.record_recovery_failed(operation_id, "restore_safety_backup_failed")
                return RestoreApplyResult(
                    success=False, operation_id=operation_id,
                    error_code="restore_safety_backup_failed",
                    error_detail="Could not create safety backup. Restore aborted.",
                )

            # Extract database to staging area
            with tempfile.NamedTemporaryFile(
                suffix=".restore-staged.sqlite3",
                dir=self._data_dir,
                delete=False,
            ) as tf:
                staged_path = Path(tf.name)

            with zipfile.ZipFile(backup_path, "r") as zf:
                with zf.open(_DB_ENTRY) as src, open(staged_path, "wb") as dst:
                    shutil.copyfileobj(src, dst)

            # Verify staged DB checksum
            with zipfile.ZipFile(backup_path, "r") as zf:
                manifest_bytes = safe_read_entry(zf, _MANIFEST_ENTRY)
                checksums_bytes = safe_read_entry(zf, _CHECKSUMS_ENTRY)
            manifest = parse_backup_manifest(manifest_bytes)
            checksums = json.loads(checksums_bytes)
            expected_db_ck = checksums.get("database_checksum") or manifest.get("database_checksum")
            if expected_db_ck:
                actual_ck = sha256_file(staged_path)
                if actual_ck != expected_db_ck:
                    raise RestoreError("restore_checksum_mismatch",
                                       "Staged database checksum mismatch.")

            # Quick check staged DB
            if not _quick_check(staged_path):
                raise RestoreError("restore_integrity_failed",
                                   "Staged database failed integrity check.")

            # Apply pending migrations to staged copy
            schema_version = manifest.get("database_schema_version", 0)
            if schema_version < LATEST_VERSION:
                _apply_pending_migrations(staged_path, self._busy_timeout_ms)

            # Final quick check after migrations
            if not _quick_check(staged_path):
                raise RestoreError("restore_post_migration_check_failed",
                                   "Database integrity check failed after migration.")

            # Atomic swap
            # 1. Checkpoint current WAL
            _checkpoint_wal(self._db_path)
            # 2. Move current DB to .restore-previous
            with tempfile.NamedTemporaryFile(
                suffix=".restore-previous.sqlite3",
                dir=self._data_dir,
                delete=False,
            ) as tf:
                previous_path = Path(tf.name)

            if self._db_path.exists():
                os.replace(self._db_path, previous_path)

            # 3. Move staged to active position
            os.replace(staged_path, self._db_path)
            staged_path = None

            # Verify new DB
            if not _quick_check(self._db_path):
                # Rollback
                self._rollback(previous_path, operation_id)
                return RestoreApplyResult(
                    success=False, operation_id=operation_id,
                    safety_backup_created=safety_created,
                    rolled_back=True,
                    error_code="restore_health_check_failed",
                    error_detail="Post-restore health check failed. Database rolled back.",
                )

            # Check schema
            conn = sqlite3.connect(str(self._db_path))
            try:
                ver_row = conn.execute(
                    "SELECT MAX(version) FROM sovereign_schema_migrations"
                ).fetchone()
                new_schema = ver_row[0] if ver_row and ver_row[0] else 0
            finally:
                conn.close()

            # Clean up previous
            if previous_path and previous_path.exists():
                try:
                    previous_path.unlink()
                except OSError:
                    pass
            previous_path = None

            self._history.record_recovery_complete(operation_id)
            logger.info('{"event": "restore_completed", "operation_id": "%s", "new_schema": %d}',
                        operation_id, new_schema)

            return RestoreApplyResult(
                success=True,
                operation_id=operation_id,
                safety_backup_created=safety_created,
                rolled_back=False,
                new_schema_version=new_schema,
            )

        except RestoreError as exc:
            # Rollback if we have a previous DB
            rolled_back = False
            if previous_path and previous_path.exists():
                rolled_back = self._rollback(previous_path, operation_id)
                previous_path = None
            else:
                self._history.record_recovery_failed(operation_id, exc.code, rolled_back=False)
            return RestoreApplyResult(
                success=False, operation_id=operation_id,
                safety_backup_created=safety_created,
                rolled_back=rolled_back,
                error_code=exc.code, error_detail=exc.safe_message,
            )
        except Exception as exc:
            rolled_back = False
            if previous_path and previous_path.exists():
                rolled_back = self._rollback(previous_path, operation_id)
                previous_path = None
            else:
                self._history.record_recovery_failed(operation_id, "restore_unexpected_error")
            logger.error('{"event": "restore_failed", "error_type": "%s"}', type(exc).__name__)
            return RestoreApplyResult(
                success=False, operation_id=operation_id,
                safety_backup_created=safety_created,
                rolled_back=rolled_back,
                error_code="restore_unexpected_error",
                error_detail="Restore failed. Database rolled back if possible.",
            )
        finally:
            if staged_path and staged_path.exists():
                try:
                    staged_path.unlink()
                except OSError:
                    pass

    def _rollback(self, previous_path: Path, operation_id: str) -> bool:
        """Restore the previous database. Returns True on success."""
        try:
            if self._db_path.exists():
                # Remove the failed restored DB
                failed_path = Path(str(self._db_path) + ".failed-restore")
                try:
                    os.replace(self._db_path, failed_path)
                    # We intentionally keep the .failed-restore for inspection outside the app
                except OSError:
                    try:
                        self._db_path.unlink()
                    except OSError:
                        pass
            os.replace(previous_path, self._db_path)
            if _quick_check(self._db_path):
                self._history.record_recovery_failed(operation_id, "restore_rolled_back", rolled_back=True)
                logger.info('{"event": "restore_rolled_back", "operation_id": "%s"}', operation_id)
                return True
            else:
                self._history.record_recovery_failed(operation_id, "restore_rollback_check_failed")
                return False
        except Exception as exc:
            logger.error('{"event": "rollback_failed", "error_type": "%s"}', type(exc).__name__)
            self._history.record_recovery_failed(operation_id, "restore_rollback_failed")
            return False
