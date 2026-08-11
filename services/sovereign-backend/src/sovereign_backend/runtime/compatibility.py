"""
Runtime compatibility resolver — Step 33.
Resolves best adapter for a model. Persists binding to database.
"""
from __future__ import annotations
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.runtime.adapter_registry import AdapterRegistry
from sovereign_backend.runtime.models import ModelCompatibilityResult

__all__ = ["CompatibilityResolver"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CompatibilityResolver:
    """Resolves and persists model-adapter compatibility."""

    def __init__(self, db_path: Path, registry: AdapterRegistry, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._registry = registry
        self._busy_timeout_ms = busy_timeout_ms

    def resolve(
        self,
        model_id: str,
        adapter_id: Optional[str] = None,
        hardware_snapshot: Optional[dict] = None,
    ) -> list[ModelCompatibilityResult]:
        """
        Resolve compatibility for a model against one or all adapters.
        Reads private source path from DB (never returns it).
        """
        # Get model source info from DB
        source_info = self._get_model_source(model_id)
        if source_info is None:
            return []

        source_path = source_info["source_path_private"]
        package_kind = source_info.get("package_kind", "unknown-model")
        size_bytes = source_info.get("size_bytes")

        # Get model metadata
        metadata = self._get_model_metadata(model_id)

        adapters = (
            [self._registry.get(adapter_id)]
            if adapter_id and self._registry.get(adapter_id)
            else self._registry.all_adapters()
        )

        results = []
        for adapter in adapters:
            if adapter is None:
                continue
            try:
                result = adapter.resolve_compatibility(
                    model_id=model_id,
                    model_source_path=source_path,
                    package_kind=package_kind,
                    model_size_bytes=size_bytes,
                    metadata=metadata,
                    hardware_snapshot=hardware_snapshot,
                )
                self._persist_binding(model_id, adapter.adapter_id, result)
                results.append(result)
            except Exception as exc:
                logger.warning(
                    '{"event": "compatibility_check_error", "adapter": "%s", '
                    '"error": "%s"}', adapter.adapter_id, type(exc).__name__,
                )

        return results

    def _get_model_source(self, model_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT source_path_private, package_kind, size_bytes "
                    "FROM sovereign_model_sources WHERE model_id=? LIMIT 1",
                    (model_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _get_model_metadata(self, model_id: str) -> Optional[dict]:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_model_metadata WHERE model_id=?",
                    (model_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None

    def _persist_binding(
        self,
        model_id: str,
        adapter_id: str,
        result: ModelCompatibilityResult,
    ) -> None:
        try:
            from sovereign_backend.database.transactions import write_transaction
            warnings_json = json.dumps(result.warnings)
            now = _now()
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                existing = conn.execute(
                    "SELECT binding_id FROM sovereign_model_runtime_bindings "
                    "WHERE model_id=? AND adapter_id=?",
                    (model_id, adapter_id),
                ).fetchone()
                if existing:
                    conn.execute(
                        "UPDATE sovereign_model_runtime_bindings SET "
                        "compatibility_state=?, compatibility_warnings_json=?, "
                        "preferred_compute_hint=?, revision=revision+1, updated_at=? "
                        "WHERE model_id=? AND adapter_id=?",
                        (result.compatibility_state, warnings_json,
                         result.preferred_compute_hint, now, model_id, adapter_id),
                    )
                else:
                    conn.execute(
                        "INSERT INTO sovereign_model_runtime_bindings "
                        "(binding_id, model_id, adapter_id, compatibility_state, "
                        "compatibility_warnings_json, preferred_compute_hint, "
                        "revision, created_at, updated_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)",
                        (str(uuid.uuid4()), model_id, adapter_id,
                         result.compatibility_state, warnings_json,
                         result.preferred_compute_hint, now, now),
                    )
        except Exception as exc:
            logger.warning(
                '{"event": "binding_persist_failed", "error": "%s"}',
                type(exc).__name__,
            )
