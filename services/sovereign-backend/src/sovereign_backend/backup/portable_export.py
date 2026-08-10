"""
Portable export service — Step 30.
Exports sanitized user data. Excludes source paths, DB IDs, migration history.
Uses a consistent snapshot via online backup API.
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
from typing import Any

from sovereign_backend.backup.archive_safety import ArchiveSafetyError
from sovereign_backend.backup.checksums import sha256_bytes, short_checksum
from sovereign_backend.backup.manifest import build_export_manifest, EXPORT_FORMAT_VERSION
from sovereign_backend.backup.models import ExportSummary
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migrations import LATEST_VERSION

__all__ = ["PortableExportService", "ExportError"]

logger = logging.getLogger(__name__)


class ExportError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _online_backup_to_temp(source_path: Path, data_dir: Path) -> Path:
    """Create a consistent SQLite snapshot via online backup API."""
    import tempfile as _tf
    with _tf.NamedTemporaryFile(suffix=".snap.sqlite3", dir=data_dir, delete=False) as tf:
        snap_path = Path(tf.name)
    src = sqlite3.connect(str(source_path))
    dst = sqlite3.connect(str(snap_path))
    try:
        src.backup(dst, pages=100)
    finally:
        dst.close()
        src.close()
    return snap_path


def _read_profile(conn: sqlite3.Connection) -> dict:
    row = conn.execute("SELECT * FROM sovereign_user_profile WHERE profile_id='local-user'").fetchone()
    if not row:
        return {}
    d = dict(row)
    # Remove internal/sensitive fields
    for k in ("profile_id",):
        d.pop(k, None)
    return d


def _read_preferences(conn: sqlite3.Connection) -> dict:
    row = conn.execute("SELECT * FROM sovereign_user_preferences WHERE preferences_id='local-preferences'").fetchone()
    if not row:
        return {}
    d = dict(row)
    for k in ("preferences_id",):
        d.pop(k, None)
    return d


def _read_projects(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM sovereign_projects ORDER BY created_at ASC").fetchall()
    result = []
    for row in rows:
        d = dict(row)
        result.append(d)
    return result


def _read_workspaces(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM sovereign_workspaces ORDER BY created_at ASC").fetchall()
    return [dict(r) for r in rows]


def _read_selection(conn: sqlite3.Connection) -> dict:
    row = conn.execute("SELECT * FROM sovereign_workspace_selection WHERE selection_id='local-selection'").fetchone()
    if not row:
        return {}
    d = dict(row)
    d.pop("selection_id", None)
    return d


def _sanitize_registry_record(d: dict) -> dict:
    """Remove private source path from registry records."""
    result = dict(d)
    # Convert local-file records to metadata-only; remove the path
    if result.get("source_mode") == "local-file":
        result["source_mode"] = "metadata-only"
        result["original_source_mode"] = "local-file"
        result["availability_state"] = "unknown"
    # Always remove the private path field
    result.pop("source_path", None)
    return result


def _read_models(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM sovereign_models ORDER BY created_at ASC").fetchall()
    return [_sanitize_registry_record(dict(r)) for r in rows]


def _read_datasets(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM sovereign_datasets ORDER BY created_at ASC").fetchall()
    return [_sanitize_registry_record(dict(r)) for r in rows]


def _read_artifacts(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM sovereign_artifacts ORDER BY created_at ASC").fetchall()
    return [_sanitize_registry_record(dict(r)) for r in rows]


class PortableExportService:
    """Creates sanitized portable export archives."""

    def __init__(self, db_path: Path, data_dir: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._data_dir = data_dir
        self._busy_timeout_ms = busy_timeout_ms

    def create_export(self, output_path: Path) -> ExportSummary:
        """Create a .sovexport archive. Uses consistent snapshot. No paths in output."""
        export_id = str(uuid.uuid4())
        snap_path: Path | None = None
        tmp_archive: Path | None = None

        try:
            # Create consistent snapshot
            snap_path = _online_backup_to_temp(self._db_path, self._data_dir)
            conn = sqlite3.connect(str(snap_path))
            conn.row_factory = sqlite3.Row
            try:
                profile = _read_profile(conn)
                preferences = _read_preferences(conn)
                projects = _read_projects(conn)
                workspaces = _read_workspaces(conn)
                selection = _read_selection(conn)
                models = _read_models(conn)
                datasets = _read_datasets(conn)
                artifacts = _read_artifacts(conn)
            finally:
                conn.close()

            # Serialize data entries
            entries: dict[str, bytes] = {
                "data/profile.json": json.dumps(profile, indent=2).encode("utf-8"),
                "data/preferences.json": json.dumps(preferences, indent=2).encode("utf-8"),
                "data/projects.json": json.dumps(projects, indent=2).encode("utf-8"),
                "data/workspaces.json": json.dumps(workspaces, indent=2).encode("utf-8"),
                "data/selection.json": json.dumps(selection, indent=2).encode("utf-8"),
                "data/models.json": json.dumps(models, indent=2).encode("utf-8"),
                "data/datasets.json": json.dumps(datasets, indent=2).encode("utf-8"),
                "data/artifacts.json": json.dumps(artifacts, indent=2).encode("utf-8"),
            }

            # Compute per-entry checksums
            data_checksums: dict[str, str] = {
                name: sha256_bytes(data) for name, data in entries.items()
            }

            # Record counts
            record_counts: dict[str, int] = {
                "profile": 1 if profile else 0,
                "preferences": 1 if preferences else 0,
                "projects": len(projects),
                "workspaces": len(workspaces),
                "selection": 1 if selection else 0,
                "models": len(models),
                "datasets": len(datasets),
                "artifacts": len(artifacts),
            }

            # Build manifest
            manifest_dict = build_export_manifest(
                export_id=export_id,
                source_schema_version=LATEST_VERSION,
                record_counts=record_counts,
                data_checksums=data_checksums,
            )
            manifest_bytes = json.dumps(manifest_dict, indent=2).encode("utf-8")

            # Checksums file
            manifest_checksum = sha256_bytes(manifest_bytes)
            checksums_dict = {
                "manifest_checksum": manifest_checksum,
                "data_checksums": data_checksums,
            }
            checksums_bytes = json.dumps(checksums_dict, indent=2).encode("utf-8")

            # Write ZIP
            out_dir = output_path.parent if output_path.parent.exists() else self._data_dir
            with tempfile.NamedTemporaryFile(suffix=".sovexport.tmp", dir=out_dir, delete=False) as tf:
                tmp_archive = Path(tf.name)

            with zipfile.ZipFile(tmp_archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("manifest.json", manifest_bytes)
                for name, data in entries.items():
                    zf.writestr(name, data)
                zf.writestr("checksums.json", checksums_bytes)

            archive_size = tmp_archive.stat().st_size
            os.replace(tmp_archive, output_path)
            tmp_archive = None

            logger.info('{"event": "export_created", "export_id": "%s"}', export_id)

            return ExportSummary(
                export_id=export_id,
                format_version=EXPORT_FORMAT_VERSION,
                source_schema_version=LATEST_VERSION,
                created_at=manifest_dict["created_at"],
                record_counts=record_counts,
                archive_size_bytes=archive_size,
            )

        except ExportError:
            raise
        except Exception as exc:
            logger.error('{"event": "export_failed", "error_type": "%s"}', type(exc).__name__)
            raise ExportError("export_creation_error", "Export creation failed.") from exc
        finally:
            if snap_path and snap_path.exists():
                try:
                    snap_path.unlink()
                except OSError:
                    pass
            if tmp_archive and tmp_archive.exists():
                try:
                    tmp_archive.unlink()
                except OSError:
                    pass
