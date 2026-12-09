"""
Model profile repository — Step 34.
Persists families, variants, profiles, and recommendations.
No private paths in responses. Optimistic concurrency on updates.
"""
from __future__ import annotations
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction

__all__ = ["ModelProfileRepository"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ModelProfileRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    # ── Families ─────────────────────────────────────────────────────────────

    def create_family(
        self,
        project_id: str,
        name: str,
        description: Optional[str] = None,
        architecture_hint: Optional[str] = None,
        parameter_count: Optional[int] = None,
    ) -> str:
        fid = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_model_families "
                "(family_id, project_id, name, description, architecture_hint, "
                "parameter_count, revision, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)",
                (fid, project_id, name, description, architecture_hint, parameter_count, now, now),
            )
        return fid

    def get_family(self, family_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_families WHERE family_id=?", (family_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_families(self, project_id: str) -> list[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_model_families WHERE project_id=? ORDER BY name ASC",
                (project_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def update_family(self, family_id: str, **fields) -> bool:
        allowed = {"name", "description", "architecture_hint", "parameter_count"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        now = _now()
        set_clause = ", ".join(f"{k}=?" for k in updates)
        values = list(updates.values()) + [now, family_id]
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                f"UPDATE sovereign_model_families SET {set_clause}, revision=revision+1, "
                f"updated_at=? WHERE family_id=?",
                values,
            )
        return True

    # ── Variants ─────────────────────────────────────────────────────────────

    def upsert_variant(
        self,
        model_id: str,
        quantization: str,
        quantization_confidence: str,
        original_label: Optional[str] = None,
        family_id: Optional[str] = None,
        runtime_compatibility: Optional[list[str]] = None,
    ) -> str:
        now = _now()
        runtime_json = json.dumps(runtime_compatibility or [])
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            existing = conn.execute(
                "SELECT variant_id FROM sovereign_model_variants WHERE model_id=?",
                (model_id,),
            ).fetchone()
            if existing:
                conn.execute(
                    "UPDATE sovereign_model_variants SET quantization=?, "
                    "quantization_original_label=?, quantization_confidence=?, "
                    "family_id=?, runtime_compatibility_json=?, "
                    "revision=revision+1, updated_at=? WHERE model_id=?",
                    (quantization, original_label, quantization_confidence,
                     family_id, runtime_json, now, model_id),
                )
                return existing[0]
            else:
                vid = str(uuid.uuid4())
                conn.execute(
                    "INSERT INTO sovereign_model_variants "
                    "(variant_id, family_id, model_id, quantization, "
                    "quantization_original_label, quantization_confidence, "
                    "runtime_compatibility_json, revision, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)",
                    (vid, family_id, model_id, quantization, original_label,
                     quantization_confidence, runtime_json, now, now),
                )
                return vid

    def get_variant(self, model_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_variants WHERE model_id=?", (model_id,)
            ).fetchone()
        return dict(row) if row else None

    def assign_to_family(self, model_id: str, family_id: str) -> bool:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "UPDATE sovereign_model_variants SET family_id=?, "
                "revision=revision+1, updated_at=? WHERE model_id=?",
                (family_id, now, model_id),
            )
            if row.rowcount == 0:
                raise ValueError("variant_not_found")
        return True

    # ── Profiles ─────────────────────────────────────────────────────────────

    def create_profile(
        self,
        model_id: str,
        name: str,
        runtime_adapter_id: str,
        compute_mode: str,
        context_size: int,
        cpu_threads: int,
        batch_size: int,
        gpu_offload_layers: int,
        memory_map_enabled: bool,
        memory_lock_enabled: bool,
        execution_timeout_seconds: int,
        description: Optional[str] = None,
        make_default: bool = False,
    ) -> str:
        pid = str(uuid.uuid4())
        now = _now()
        is_default = 0
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            # Check if this is the first active profile
            existing_count = conn.execute(
                "SELECT COUNT(*) FROM sovereign_model_profiles "
                "WHERE model_id=? AND status='active'",
                (model_id,),
            ).fetchone()[0]
            if existing_count == 0 or make_default:
                # Clear existing default
                conn.execute(
                    "UPDATE sovereign_model_profiles SET is_default=0, "
                    "revision=revision+1, updated_at=? WHERE model_id=?",
                    (now, model_id),
                )
                is_default = 1
            conn.execute(
                "INSERT INTO sovereign_model_profiles "
                "(profile_id, model_id, name, description, runtime_adapter_id, "
                "compute_mode, context_size, cpu_threads, batch_size, "
                "gpu_offload_layers, memory_map_enabled, memory_lock_enabled, "
                "execution_timeout_seconds, status, is_default, revision, "
                "created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, 1, ?, ?)",
                (pid, model_id, name, description, runtime_adapter_id,
                 compute_mode, context_size, cpu_threads, batch_size,
                 gpu_offload_layers, 1 if memory_map_enabled else 0,
                 1 if memory_lock_enabled else 0,
                 execution_timeout_seconds, is_default, now, now),
            )
        return pid

    def get_profile(self, profile_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_profiles WHERE profile_id=?",
                (profile_id,),
            ).fetchone()
        return dict(row) if row else None

    def list_profiles(self, model_id: str, include_archived: bool = False) -> list[dict]:
        query = "SELECT * FROM sovereign_model_profiles WHERE model_id=?"
        if not include_archived:
            query += " AND status='active'"
        query += " ORDER BY is_default DESC, created_at ASC"
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(query, (model_id,)).fetchall()
        return [dict(r) for r in rows]

    def update_profile(
        self,
        profile_id: str,
        expected_revision: int,
        **fields,
    ) -> bool:
        allowed = {
            "name", "description", "compute_mode", "context_size",
            "cpu_threads", "batch_size", "gpu_offload_layers",
            "memory_map_enabled", "memory_lock_enabled",
            "execution_timeout_seconds",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        now = _now()
        set_clause = ", ".join(f"{k}=?" for k in updates)
        values = list(updates.values()) + [now, profile_id, expected_revision]
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                f"UPDATE sovereign_model_profiles SET {set_clause}, "
                f"revision=revision+1, updated_at=? "
                f"WHERE profile_id=? AND revision=?",
                values,
            )
            if row.rowcount == 0:
                raise ValueError("revision_conflict")
        return True

    def duplicate_profile(self, profile_id: str, new_name: str) -> str:
        source = self.get_profile(profile_id)
        if source is None:
            raise ValueError("profile_not_found")
        return self.create_profile(
            model_id=source["model_id"],
            name=new_name,
            runtime_adapter_id=source["runtime_adapter_id"],
            compute_mode=source["compute_mode"],
            context_size=source["context_size"],
            cpu_threads=source["cpu_threads"],
            batch_size=source["batch_size"],
            gpu_offload_layers=source["gpu_offload_layers"],
            memory_map_enabled=bool(source["memory_map_enabled"]),
            memory_lock_enabled=bool(source["memory_lock_enabled"]),
            execution_timeout_seconds=source["execution_timeout_seconds"],
            description=source.get("description"),
            make_default=False,
        )

    def archive_profile(self, profile_id: str) -> bool:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            # Cannot archive default profile without clearing default first
            row = conn.execute(
                "SELECT is_default FROM sovereign_model_profiles WHERE profile_id=?",
                (profile_id,),
            ).fetchone()
            if row is None:
                raise ValueError("profile_not_found")
            if row and row[0]:
                raise ValueError("cannot_archive_default_profile")
            conn.execute(
                "UPDATE sovereign_model_profiles SET status='archived', "
                "is_default=0, archived_at=?, revision=revision+1, updated_at=? "
                "WHERE profile_id=?",
                (now, now, profile_id),
            )
        return True

    def restore_profile(self, profile_id: str) -> bool:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "UPDATE sovereign_model_profiles SET status='active', "
                "archived_at=NULL, revision=revision+1, updated_at=? "
                "WHERE profile_id=?",
                (now, profile_id),
            )
            if row.rowcount == 0:
                raise ValueError("profile_not_found")
        return True

    def set_default(self, profile_id: str, expected_revision: int) -> bool:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT model_id, revision, status FROM sovereign_model_profiles "
                "WHERE profile_id=?",
                (profile_id,),
            ).fetchone()
            if row is None:
                raise ValueError("profile_not_found")
            model_id, revision, status = row
            if status == "archived":
                raise ValueError("cannot_set_archived_as_default")
            if revision != expected_revision:
                raise ValueError("revision_conflict")
            # Clear all defaults for this model
            conn.execute(
                "UPDATE sovereign_model_profiles SET is_default=0, "
                "revision=revision+1, updated_at=? WHERE model_id=?",
                (now, model_id),
            )
            # Set new default
            conn.execute(
                "UPDATE sovereign_model_profiles SET is_default=1, "
                "revision=revision+1, updated_at=? WHERE profile_id=?",
                (now, profile_id),
            )
        return True

    # ── Recommendations ──────────────────────────────────────────────────────

    def save_recommendation(
        self,
        model_id: str,
        recommendation_json: dict,
        resource_tier: Optional[str],
        expires_at: str,
        hardware_snapshot_revision: Optional[int] = None,
        recommendation_id: Optional[str] = None,
    ) -> str:
        rec_id = recommendation_id or str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            # Keep at most 5 recommendations per model
            old = conn.execute(
                "SELECT recommendation_id FROM sovereign_model_profile_recommendations "
                "WHERE model_id=? ORDER BY created_at ASC",
                (model_id,),
            ).fetchall()
            if len(old) >= 5:
                for r in old[: len(old) - 4]:
                    conn.execute(
                        "DELETE FROM sovereign_model_profile_recommendations "
                        "WHERE recommendation_id=?",
                        (r[0],),
                    )
            conn.execute(
                "INSERT INTO sovereign_model_profile_recommendations "
                "(recommendation_id, model_id, hardware_snapshot_revision, "
                "resource_tier, recommendation_json, created_at, expires_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (rec_id, model_id, hardware_snapshot_revision, resource_tier,
                 json.dumps(recommendation_json), now, expires_at),
            )
        return rec_id

    def get_recommendations(self, model_id: str) -> list[dict]:
        now = _now()
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_model_profile_recommendations "
                "WHERE model_id=? AND expires_at > ? ORDER BY created_at DESC LIMIT 5",
                (model_id, now),
            ).fetchall()
        recommendations = []
        for row in rows:
            recommendation = dict(row)
            try:
                recommendation["recommendation"] = json.loads(
                    recommendation.pop("recommendation_json")
                )
            except (TypeError, ValueError, json.JSONDecodeError):
                recommendation["recommendation"] = {}
            recommendations.append(recommendation)
        return recommendations
