"""
Model discovery repository — Step 32.
Persists discovery runs, candidates, sources, and metadata.
Never returns private source paths.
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

__all__ = ["DiscoveryRepository"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class DiscoveryRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _table_exists(self, name: str) -> bool:
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (name,)
                ).fetchone()
            return row is not None
        except Exception:
            return False

    # ── Discovery Runs ──────────────────────────────────────────────────────

    def create_run(
        self,
        project_id: str,
        workspace_id: Optional[str],
        source_kind: str,
        source_root_private: str,
        created_by_job_id: Optional[str] = None,
    ) -> str:
        run_id = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_model_discovery_runs "
                "(discovery_run_id, project_id, workspace_id, source_kind, source_root_private, "
                "status, visited_entry_count, candidate_count, warning_count, started_at, "
                "created_by_job_id) VALUES (?, ?, ?, ?, ?, 'queued', 0, 0, 0, ?, ?)",
                (run_id, project_id, workspace_id, source_kind,
                 source_root_private, now, created_by_job_id),
            )
        return run_id

    def update_run_status(
        self,
        run_id: str,
        status: str,
        visited: int = 0,
        candidate_count: int = 0,
        warning_count: int = 0,
        failure_code: Optional[str] = None,
    ) -> None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "UPDATE sovereign_model_discovery_runs SET "
                "status=?, visited_entry_count=?, candidate_count=?, warning_count=?, "
                "completed_at=?, failure_code=? WHERE discovery_run_id=?",
                (status, visited, candidate_count, warning_count, now, failure_code, run_id),
            )

    def get_run(self, run_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_discovery_runs WHERE discovery_run_id=?",
                (run_id,),
            ).fetchone()
        if row is None:
            return None
        d = dict(row)
        d.pop("source_root_private", None)  # Never return private path
        return d

    def list_runs(self, project_id: str, limit: int = 20) -> list[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_model_discovery_runs "
                "WHERE project_id=? ORDER BY started_at DESC LIMIT ?",
                (project_id, limit),
            ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d.pop("source_root_private", None)
            result.append(d)
        return result

    def get_run_source_root(self, run_id: str) -> Optional[str]:
        """Return private source root for internal use only."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT source_root_private FROM sovereign_model_discovery_runs "
                "WHERE discovery_run_id=?", (run_id,),
            ).fetchone()
        return row[0] if row else None

    # ── Candidates ──────────────────────────────────────────────────────────

    def save_candidates(self, run_id: str, candidates: list[dict]) -> list[str]:
        """Persist candidates. Returns list of candidate IDs."""
        now = _now()
        ids = []
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            for c in candidates:
                cid = str(uuid.uuid4())
                warnings = json.dumps(c.get("warnings", []))
                runtime = json.dumps(c.get("runtime_compatibility") or [])
                conn.execute(
                    "INSERT INTO sovereign_model_discovery_candidates "
                    "(candidate_id, discovery_run_id, package_kind, source_kind, "
                    "source_path_private, safe_name, format_label, architecture_hint, "
                    "quantization_hint, context_length, parameter_count, size_bytes, "
                    "shard_count, runtime_compatibility, metadata_confidence, "
                    "candidate_state, warning_codes_json, revision, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'detected', ?, 1, ?, ?)",
                    (
                        cid, run_id,
                        c.get("package_kind", "unknown-model"),
                        c.get("source_kind", "single-file"),
                        c.get("source_path_private", ""),
                        c.get("safe_name", ""),
                        c.get("format_label"),
                        c.get("architecture_hint"),
                        c.get("quantization_hint"),
                        c.get("context_length"),
                        c.get("parameter_count"),
                        c.get("size_bytes"),
                        c.get("shard_count"),
                        runtime,
                        c.get("metadata_confidence", "unknown"),
                        warnings, now, now,
                    ),
                )
                ids.append(cid)
        return ids

    def get_candidate(self, candidate_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_discovery_candidates WHERE candidate_id=?",
                (candidate_id,),
            ).fetchone()
        if row is None:
            return None
        d = dict(row)
        d.pop("source_path_private", None)
        return d

    def get_candidate_private_path(self, candidate_id: str) -> Optional[str]:
        """Return private path for internal use only."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT source_path_private FROM sovereign_model_discovery_candidates "
                "WHERE candidate_id=?", (candidate_id,),
            ).fetchone()
        return row[0] if row else None

    def list_candidates(self, run_id: str) -> list[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_model_discovery_candidates "
                "WHERE discovery_run_id=? ORDER BY created_at ASC",
                (run_id,),
            ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d.pop("source_path_private", None)
            result.append(d)
        return result

    def update_candidate_state(
        self,
        candidate_id: str,
        state: str,
        registered_model_id: Optional[str] = None,
    ) -> None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "UPDATE sovereign_model_discovery_candidates SET "
                "candidate_state=?, registered_model_id=?, revision=revision+1, "
                "updated_at=? WHERE candidate_id=?",
                (state, registered_model_id, now, candidate_id),
            )

    # ── Sources ─────────────────────────────────────────────────────────────

    def create_source(
        self,
        model_id: str,
        source_kind: str,
        source_path_private: str,
        safe_name: str,
        package_kind: str,
        size_bytes: Optional[int] = None,
        shard_count: Optional[int] = None,
    ) -> str:
        source_id = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_model_sources "
                "(model_source_id, model_id, source_kind, source_path_private, safe_name, "
                "package_kind, availability_state, size_bytes, shard_count, "
                "revision, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, 'available', ?, ?, 1, ?, ?)",
                (source_id, model_id, source_kind, source_path_private, safe_name,
                 package_kind, size_bytes, shard_count, now, now),
            )
        return source_id

    def find_source_by_private_path(self, source_path_private: str) -> Optional[dict]:
        """Find existing source by private path (for duplicate detection)."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_sources WHERE source_path_private=? LIMIT 1",
                (source_path_private,),
            ).fetchone()
        if row is None:
            return None
        d = dict(row)
        d.pop("source_path_private", None)
        return d

    def refresh_source_availability(self, model_id: str) -> Optional[str]:
        """Check if source file/directory still exists. Returns new state."""
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT model_source_id, source_path_private FROM sovereign_model_sources "
                "WHERE model_id=?", (model_id,),
            ).fetchone()
        if row is None:
            return None

        source_id, path_str = row[0], row[1]
        new_state = "available" if Path(path_str).exists() else "missing"
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "UPDATE sovereign_model_sources SET availability_state=?, "
                "revision=revision+1, updated_at=? WHERE model_source_id=?",
                (new_state, now, source_id),
            )
        return new_state

    # ── Metadata ────────────────────────────────────────────────────────────

    def upsert_metadata(
        self,
        model_id: str,
        architecture_hint: Optional[str] = None,
        model_family_hint: Optional[str] = None,
        quantization_hint: Optional[str] = None,
        context_length: Optional[int] = None,
        parameter_count: Optional[int] = None,
        tensor_count: Optional[int] = None,
        tokenizer_type: Optional[str] = None,
        runtime_compatibility: Optional[list[str]] = None,
        metadata_confidence: str = "unknown",
    ) -> None:
        now = _now()
        runtime_json = json.dumps(runtime_compatibility or [])
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            existing = conn.execute(
                "SELECT model_id FROM sovereign_model_metadata WHERE model_id=?",
                (model_id,),
            ).fetchone()
            if existing:
                conn.execute(
                    "UPDATE sovereign_model_metadata SET "
                    "architecture_hint=?, model_family_hint=?, quantization_hint=?, "
                    "context_length=?, parameter_count=?, tensor_count=?, tokenizer_type=?, "
                    "runtime_compatibility_json=?, metadata_confidence=?, "
                    "metadata_revision=metadata_revision+1, updated_at=? WHERE model_id=?",
                    (architecture_hint, model_family_hint, quantization_hint,
                     context_length, parameter_count, tensor_count, tokenizer_type,
                     runtime_json, metadata_confidence, now, model_id),
                )
            else:
                conn.execute(
                    "INSERT INTO sovereign_model_metadata "
                    "(model_id, architecture_hint, model_family_hint, quantization_hint, "
                    "context_length, parameter_count, tensor_count, tokenizer_type, "
                    "runtime_compatibility_json, metadata_confidence, metadata_revision, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)",
                    (model_id, architecture_hint, model_family_hint, quantization_hint,
                     context_length, parameter_count, tensor_count, tokenizer_type,
                     runtime_json, metadata_confidence, now),
                )

    def get_metadata(self, model_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_metadata WHERE model_id=?",
                (model_id,),
            ).fetchone()
        return dict(row) if row else None
