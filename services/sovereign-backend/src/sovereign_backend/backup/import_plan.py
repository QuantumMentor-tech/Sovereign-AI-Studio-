"""
Portable import planner — Step 30.
Read-only analysis. Never mutates the database.
"""
from __future__ import annotations
import json
import logging
import sqlite3
import zipfile
from pathlib import Path
from typing import Any

from sovereign_backend.backup.archive_safety import validate_export_archive, safe_read_entry
from sovereign_backend.backup.checksums import sha256_bytes, ChecksumError
from sovereign_backend.backup.manifest import parse_export_manifest, ManifestError
from sovereign_backend.backup.models import ImportPlanEntry, ImportPlanSummary
from sovereign_backend.database.connection import open_connection

__all__ = ["ImportPlanner", "ImportPlanError"]

logger = logging.getLogger(__name__)

SUPPORTED_ENTITIES = frozenset({
    "profile", "preferences", "projects", "workspaces",
    "selection", "models", "datasets", "artifacts",
})


class ImportPlanError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def _load_export_data(archive_path: Path) -> tuple[dict, dict[str, Any]]:
    """Load and verify export archive. Returns (manifest, data_dict)."""
    try:
        validate_export_archive(archive_path)
    except Exception as exc:
        raise ImportPlanError(getattr(exc, "code", "archive_invalid"),
                              getattr(exc, "safe_message", "Invalid export archive."))

    with zipfile.ZipFile(archive_path, "r") as zf:
        try:
            manifest_bytes = safe_read_entry(zf, "manifest.json")
            checksums_bytes = safe_read_entry(zf, "checksums.json")
        except Exception as exc:
            raise ImportPlanError(getattr(exc, "code", "archive_read_error"),
                                  getattr(exc, "safe_message", "Could not read archive."))

        try:
            manifest = parse_export_manifest(manifest_bytes)
        except ManifestError as exc:
            raise ImportPlanError(exc.code, exc.safe_message)

        try:
            checksums = json.loads(checksums_bytes)
        except Exception:
            raise ImportPlanError("export_checksums_invalid", "Checksums file is not valid JSON.")

        # Verify manifest checksum
        actual_mf_ck = sha256_bytes(manifest_bytes)
        if actual_mf_ck != checksums.get("manifest_checksum", ""):
            raise ImportPlanError("export_checksum_mismatch", "Export manifest checksum mismatch.")

        data: dict[str, Any] = {}
        data_checksums = checksums.get("data_checksums", {})
        data_entry_names = [
            "data/profile.json", "data/preferences.json", "data/projects.json",
            "data/workspaces.json", "data/selection.json", "data/models.json",
            "data/datasets.json", "data/artifacts.json",
        ]
        for entry_name in data_entry_names:
            try:
                raw = safe_read_entry(zf, entry_name, max_bytes=20 * 1024 * 1024)
            except Exception as exc:
                raise ImportPlanError(getattr(exc, "code", "archive_read_error"),
                                      getattr(exc, "safe_message", f"Could not read {entry_name}"))
            # Verify data checksum
            expected_ck = data_checksums.get(entry_name, "")
            if expected_ck and sha256_bytes(raw) != expected_ck:
                raise ImportPlanError("export_checksum_mismatch",
                                      f"Data checksum mismatch for {entry_name}.")
            key = entry_name.replace("data/", "").replace(".json", "")
            try:
                data[key] = json.loads(raw)
            except Exception:
                raise ImportPlanError("export_data_invalid_json",
                                      f"Export data entry is not valid JSON.")

    return manifest, data


def _plan_singleton(
    entity_kind: str,
    imported: dict,
    local: dict | None,
) -> ImportPlanEntry:
    if not imported:
        return ImportPlanEntry(
            entity_kind=entity_kind, record_id=entity_kind,
            action="skip", reason="empty in export",
        )
    if local is None:
        return ImportPlanEntry(
            entity_kind=entity_kind, record_id=entity_kind,
            action="create",
        )
    # Compare fields
    conflict_fields = [k for k, v in imported.items() if local.get(k) != v]
    if not conflict_fields:
        return ImportPlanEntry(
            entity_kind=entity_kind, record_id=entity_kind,
            action="skip", reason="exact duplicate",
        )
    return ImportPlanEntry(
        entity_kind=entity_kind, record_id=entity_kind,
        action="conflict", conflict_fields=conflict_fields,
    )


def _plan_records(
    entity_kind: str,
    id_field: str,
    name_field: str | None,
    imported_list: list[dict],
    local_by_id: dict[str, dict],
    local_names: set[str],
) -> list[ImportPlanEntry]:
    entries = []
    for rec in imported_list:
        rec_id = rec.get(id_field, "")
        if not rec_id:
            entries.append(ImportPlanEntry(
                entity_kind=entity_kind, record_id="unknown",
                action="invalid", reason="missing ID field",
            ))
            continue
        local_rec = local_by_id.get(rec_id)
        if local_rec is None:
            # Check name conflict
            if name_field and rec.get(name_field):
                name_val = str(rec[name_field]).lower()
                if name_val in local_names:
                    entries.append(ImportPlanEntry(
                        entity_kind=entity_kind, record_id=rec_id,
                        display_name=rec.get(name_field),
                        action="conflict",
                        conflict_fields=["name"],
                        reason="name conflict with existing record",
                    ))
                    continue
            entries.append(ImportPlanEntry(
                entity_kind=entity_kind, record_id=rec_id,
                display_name=rec.get(name_field) if name_field else None,
                action="create",
            ))
        else:
            # Same ID — check for differences
            diff_fields = [k for k, v in rec.items() if local_rec.get(k) != v
                           and k not in ("created_at", "updated_at", "revision")]
            if not diff_fields:
                entries.append(ImportPlanEntry(
                    entity_kind=entity_kind, record_id=rec_id,
                    display_name=rec.get(name_field) if name_field else None,
                    action="skip", reason="exact duplicate",
                ))
            else:
                entries.append(ImportPlanEntry(
                    entity_kind=entity_kind, record_id=rec_id,
                    display_name=rec.get(name_field) if name_field else None,
                    action="conflict", conflict_fields=diff_fields,
                ))
    return entries


class ImportPlanner:
    """Read-only import plan builder. Never writes to the database."""

    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def build_plan(self, archive_path: Path) -> ImportPlanSummary:
        """Build import plan. Read-only."""
        manifest, data = _load_export_data(archive_path)

        entries: list[ImportPlanEntry] = []

        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.row_factory = sqlite3.Row
            # Profile singleton
            local_profile_row = conn.execute(
                "SELECT * FROM sovereign_user_profile WHERE profile_id='local-user'"
            ).fetchone()
            local_profile = dict(local_profile_row) if local_profile_row else None
            entries.append(_plan_singleton("profile", data.get("profile", {}), local_profile))

            # Preferences singleton
            local_prefs_row = conn.execute(
                "SELECT * FROM sovereign_user_preferences WHERE preferences_id='local-preferences'"
            ).fetchone()
            local_prefs = dict(local_prefs_row) if local_prefs_row else None
            entries.append(_plan_singleton("preferences", data.get("preferences", {}), local_prefs))

            # Projects
            proj_rows = conn.execute("SELECT * FROM sovereign_projects").fetchall()
            local_projs = {r["project_id"]: dict(r) for r in proj_rows}
            local_proj_names = {str(r["name"]).lower() for r in proj_rows if r["status"] == "active"}
            entries.extend(_plan_records(
                "project", "project_id", "name",
                data.get("projects", []), local_projs, local_proj_names,
            ))

            # Workspaces
            ws_rows = conn.execute("SELECT * FROM sovereign_workspaces").fetchall()
            local_ws = {r["workspace_id"]: dict(r) for r in ws_rows}
            local_ws_names = {str(r["name"]).lower() for r in ws_rows if r["status"] == "active"}
            entries.extend(_plan_records(
                "workspace", "workspace_id", "name",
                data.get("workspaces", []), local_ws, local_ws_names,
            ))

            # Models
            model_rows = conn.execute("SELECT * FROM sovereign_models").fetchall()
            local_models = {r["model_id"]: dict(r) for r in model_rows}
            local_model_names = {str(r["name"]).lower() for r in model_rows}
            entries.extend(_plan_records(
                "model", "model_id", "name",
                data.get("models", []), local_models, local_model_names,
            ))

            # Datasets
            ds_rows = conn.execute("SELECT * FROM sovereign_datasets").fetchall()
            local_ds = {r["dataset_id"]: dict(r) for r in ds_rows}
            local_ds_names = {str(r["name"]).lower() for r in ds_rows}
            entries.extend(_plan_records(
                "dataset", "dataset_id", "name",
                data.get("datasets", []), local_ds, local_ds_names,
            ))

            # Artifacts
            art_rows = conn.execute("SELECT * FROM sovereign_artifacts").fetchall()
            local_art = {r["artifact_id"]: dict(r) for r in art_rows}
            local_art_names = {str(r["name"]).lower() for r in art_rows}
            entries.extend(_plan_records(
                "artifact", "artifact_id", "name",
                data.get("artifacts", []), local_art, local_art_names,
            ))

        # Count by action
        from collections import Counter
        counts = dict(Counter(e.action for e in entries))
        has_conflicts = counts.get("conflict", 0) > 0
        has_invalid = counts.get("invalid", 0) > 0
        can_apply = not has_invalid

        return ImportPlanSummary(
            export_id=manifest.get("export_id", ""),
            source_schema_version=manifest.get("source_schema_version", 0),
            source_format_version=manifest.get("format_version", ""),
            created_at=manifest.get("created_at", ""),
            entries=entries,
            counts=counts,
            has_conflicts=has_conflicts,
            has_invalid=has_invalid,
            can_apply=can_apply,
        )
