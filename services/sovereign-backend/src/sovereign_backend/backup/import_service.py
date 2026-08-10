"""
Portable import executor — Step 30.
Transactional merge. Validates, plans, applies in dependency order.
"""
from __future__ import annotations
import json
import logging
import sqlite3
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.backup.import_plan import ImportPlanner, ImportPlanError, _load_export_data
from sovereign_backend.backup.models import (
    ImportApplyResult, ImportPlanSummary, ConflictChoice,
)
from sovereign_backend.backup.recovery_history import RecoveryHistoryManager
from sovereign_backend.database.connection import open_connection

__all__ = ["ImportService", "ImportServiceError"]

logger = logging.getLogger(__name__)


class ImportServiceError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _apply_profile(conn: sqlite3.Connection, imported: dict, resolution: str | None) -> int:
    if not imported:
        return 0
    if resolution == "skip" or resolution is None or resolution == "keep-local":
        return 0
    row = conn.execute(
        "SELECT profile_id FROM sovereign_user_profile WHERE profile_id='local-user'"
    ).fetchone()
    now = _now()
    if row is None:
        conn.execute(
            "INSERT OR IGNORE INTO sovereign_user_profile "
            "(profile_id, display_name, preferred_name, locale, time_zone, revision, created_at, updated_at) "
            "VALUES ('local-user', ?, ?, ?, ?, 1, ?, ?)",
            (imported.get("display_name"), imported.get("preferred_name"),
             imported.get("locale", "en"), imported.get("time_zone", "UTC"), now, now),
        )
        return 1
    if resolution == "use-imported":
        conn.execute(
            "UPDATE sovereign_user_profile SET display_name=?, preferred_name=?, "
            "locale=?, time_zone=?, updated_at=?, revision=revision+1 WHERE profile_id='local-user'",
            (imported.get("display_name"), imported.get("preferred_name"),
             imported.get("locale", "en"), imported.get("time_zone", "UTC"), now),
        )
        return 1
    return 0


def _apply_preferences(conn: sqlite3.Connection, imported: dict, resolution: str | None) -> int:
    if not imported:
        return 0
    if resolution == "skip" or resolution is None or resolution == "keep-local":
        return 0
    row = conn.execute(
        "SELECT preferences_id FROM sovereign_user_preferences WHERE preferences_id='local-preferences'"
    ).fetchone()
    now = _now()
    approved_fields = {
        "onboarding_completed", "sidebar_collapsed", "restore_last_route",
        "last_route_id", "motion_preference",
    }
    if row is None:
        conn.execute(
            "INSERT OR IGNORE INTO sovereign_user_preferences "
            "(preferences_id, onboarding_completed, sidebar_collapsed, restore_last_route, "
            "last_route_id, motion_preference, revision, created_at, updated_at) "
            "VALUES ('local-preferences', ?, ?, ?, ?, ?, 1, ?, ?)",
            (imported.get("onboarding_completed", False),
             imported.get("sidebar_collapsed", False),
             imported.get("restore_last_route", False),
             imported.get("last_route_id"),
             imported.get("motion_preference", "system"),
             now, now),
        )
        return 1
    if resolution == "use-imported":
        conn.execute(
            "UPDATE sovereign_user_preferences SET "
            "onboarding_completed=?, sidebar_collapsed=?, restore_last_route=?, "
            "last_route_id=?, motion_preference=?, updated_at=?, revision=revision+1 "
            "WHERE preferences_id='local-preferences'",
            (imported.get("onboarding_completed", False),
             imported.get("sidebar_collapsed", False),
             imported.get("restore_last_route", False),
             imported.get("last_route_id"),
             imported.get("motion_preference", "system"),
             now),
        )
        return 1
    return 0


def _apply_projects(
    conn: sqlite3.Connection,
    projects: list[dict],
    conflict_map: dict[str, str],
    id_remap: dict[str, str],
) -> int:
    count = 0
    now = _now()
    for rec in projects:
        proj_id = rec.get("project_id", "")
        if not proj_id:
            continue
        resolution = conflict_map.get(proj_id, "create")
        if resolution == "skip":
            continue
        existing = conn.execute(
            "SELECT project_id FROM sovereign_projects WHERE project_id=?", (proj_id,)
        ).fetchone()
        if existing and resolution == "keep-local":
            continue
        if existing and resolution == "use-imported":
            conn.execute(
                "UPDATE sovereign_projects SET name=?, description=?, status=?, "
                "updated_at=?, revision=revision+1 WHERE project_id=?",
                (rec.get("name"), rec.get("description"), rec.get("status", "active"), now, proj_id),
            )
            count += 1
        elif not existing:
            new_id = proj_id
            # Conflict → create-copy: new ID
            if resolution == "create-copy":
                new_id = str(uuid.uuid4())
                id_remap[proj_id] = new_id
            conn.execute(
                "INSERT OR IGNORE INTO sovereign_projects "
                "(project_id, name, description, status, revision, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, 1, ?, ?)",
                (new_id, rec.get("name"), rec.get("description"),
                 rec.get("status", "active"), now, now),
            )
            count += 1
    return count


def _apply_workspaces(
    conn: sqlite3.Connection,
    workspaces: list[dict],
    conflict_map: dict[str, str],
    id_remap: dict[str, str],
) -> int:
    count = 0
    now = _now()
    for rec in workspaces:
        ws_id = rec.get("workspace_id", "")
        if not ws_id:
            continue
        proj_id = rec.get("project_id", "")
        # Remap project_id if needed
        proj_id = id_remap.get(proj_id, proj_id)
        # Verify parent exists
        parent = conn.execute(
            "SELECT project_id FROM sovereign_projects WHERE project_id=?", (proj_id,)
        ).fetchone()
        if not parent:
            continue  # Skip workspace with missing parent
        resolution = conflict_map.get(ws_id, "create")
        if resolution == "skip":
            continue
        existing = conn.execute(
            "SELECT workspace_id FROM sovereign_workspaces WHERE workspace_id=?", (ws_id,)
        ).fetchone()
        if existing and resolution == "keep-local":
            continue
        if existing and resolution == "use-imported":
            conn.execute(
                "UPDATE sovereign_workspaces SET name=?, workspace_type=?, status=?, "
                "updated_at=?, revision=revision+1 WHERE workspace_id=?",
                (rec.get("name"), rec.get("workspace_type", "general"),
                 rec.get("status", "active"), now, ws_id),
            )
            count += 1
        elif not existing:
            new_id = ws_id
            if resolution == "create-copy":
                new_id = str(uuid.uuid4())
                id_remap[ws_id] = new_id
            conn.execute(
                "INSERT OR IGNORE INTO sovereign_workspaces "
                "(workspace_id, project_id, name, workspace_type, status, "
                "revision, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 1, ?, ?)",
                (new_id, proj_id, rec.get("name"), rec.get("workspace_type", "general"),
                 rec.get("status", "active"), now, now),
            )
            count += 1
    return count


def _apply_registry(
    conn: sqlite3.Connection,
    records: list[dict],
    table: str,
    id_field: str,
    conflict_map: dict[str, str],
) -> int:
    count = 0
    now = _now()
    # Get column names from table
    cols_info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    col_names = [c[1] for c in cols_info]

    for rec in records:
        rec_id = rec.get(id_field, "")
        if not rec_id:
            continue
        # Always metadata-only on import
        rec = dict(rec)
        rec["source_mode"] = "metadata-only"
        rec.pop("source_path", None)
        rec["availability_state"] = "unknown"

        resolution = conflict_map.get(rec_id, "create")
        if resolution == "skip":
            continue
        existing = conn.execute(
            f"SELECT {id_field} FROM {table} WHERE {id_field}=?", (rec_id,)
        ).fetchone()
        if existing and resolution == "keep-local":
            continue
        if existing and resolution == "use-imported":
            conn.execute(
                f"UPDATE {table} SET name=?, description=?, status=?, "
                f"updated_at=?, revision=revision+1 WHERE {id_field}=?",
                (rec.get("name"), rec.get("description"),
                 rec.get("status", "active"), now, rec_id),
            )
            count += 1
        elif not existing:
            new_id = rec_id
            if resolution == "create-copy":
                new_id = str(uuid.uuid4())

            # Build insert from known safe fields only
            safe_cols = [c for c in col_names if c in rec or c == id_field]
            placeholders = ", ".join("?" for _ in safe_cols)
            values = []
            for c in safe_cols:
                if c == id_field:
                    values.append(new_id)
                elif c == "created_at" and c not in rec:
                    values.append(now)
                elif c == "updated_at" and c not in rec:
                    values.append(now)
                elif c == "revision" and c not in rec:
                    values.append(1)
                elif c == "source_path":
                    values.append(None)
                else:
                    values.append(rec.get(c))
            conn.execute(
                f"INSERT OR IGNORE INTO {table} ({', '.join(safe_cols)}) "
                f"VALUES ({placeholders})",
                values,
            )
            count += 1
    return count


class ImportService:
    """Applies a portable import transactionally."""

    def __init__(self, db_path: Path, data_dir: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._data_dir = data_dir
        self._busy_timeout_ms = busy_timeout_ms
        self._history = RecoveryHistoryManager(db_path, busy_timeout_ms)

    def apply_import(
        self,
        archive_path: Path,
        conflict_resolutions: list[ConflictChoice],
    ) -> ImportApplyResult:
        """Apply a portable import transactionally."""
        operation_id = str(uuid.uuid4())

        # Load and validate
        try:
            manifest, data = _load_export_data(archive_path)
        except ImportPlanError as exc:
            return ImportApplyResult(
                success=False, operation_id=operation_id,
                error_code=exc.code, error_detail=exc.safe_message,
            )

        self._history.record_recovery_start(
            operation_id, "portable-import",
            manifest.get("format_version"), manifest.get("source_schema_version"),
        )

        # Build conflict map: record_id -> resolution
        conflict_map: dict[str, str] = {c.record_id: c.resolution for c in conflict_resolutions}
        id_remap: dict[str, str] = {}

        created = updated = skipped = 0

        try:
            conn = sqlite3.connect(str(self._db_path))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("BEGIN")
            try:
                # Apply in dependency order
                prof_res = conflict_map.get("profile")
                n = _apply_profile(conn, data.get("profile", {}), prof_res)
                created += n

                pref_res = conflict_map.get("preferences")
                n = _apply_preferences(conn, data.get("preferences", {}), pref_res)
                created += n

                n = _apply_projects(conn, data.get("projects", []), conflict_map, id_remap)
                created += n

                n = _apply_workspaces(conn, data.get("workspaces", []), conflict_map, id_remap)
                created += n

                n = _apply_registry(
                    conn, data.get("models", []), "sovereign_models", "model_id", conflict_map
                )
                created += n

                n = _apply_registry(
                    conn, data.get("datasets", []), "sovereign_datasets", "dataset_id", conflict_map
                )
                created += n

                n = _apply_registry(
                    conn, data.get("artifacts", []), "sovereign_artifacts", "artifact_id", conflict_map
                )
                created += n

                conn.execute("COMMIT")
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except Exception:
                    pass
                raise
            finally:
                conn.close()

            # Quick check
            check_conn = sqlite3.connect(str(self._db_path))
            row = check_conn.execute("PRAGMA quick_check").fetchone()
            check_conn.close()
            if not (row and str(row[0]).strip().lower() == "ok"):
                self._history.record_recovery_failed(operation_id, "import_integrity_failed")
                return ImportApplyResult(
                    success=False, operation_id=operation_id,
                    error_code="import_integrity_failed",
                    error_detail="Database integrity check failed after import.",
                )

            self._history.record_recovery_complete(operation_id)
            logger.info('{"event": "import_applied", "operation_id": "%s", "created": %d}',
                        operation_id, created)
            return ImportApplyResult(
                success=True, operation_id=operation_id,
                records_created=created, records_updated=updated, records_skipped=skipped,
            )

        except Exception as exc:
            self._history.record_recovery_failed(operation_id, "import_transaction_failed")
            logger.error('{"event": "import_failed", "error_type": "%s"}', type(exc).__name__)
            return ImportApplyResult(
                success=False, operation_id=operation_id,
                error_code="import_transaction_failed",
                error_detail="Import transaction failed and was rolled back.",
            )
