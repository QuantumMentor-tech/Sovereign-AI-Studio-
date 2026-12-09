"""
Runtime coordinator — Step 33.
Owns the adapter registry. Enforces one active execution.
Handles probe, compatibility, prepare, generate, stop, shutdown.
"""
from __future__ import annotations
import asyncio
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.runtime.adapter_registry import AdapterRegistry, build_default_registry
from sovereign_backend.runtime.compatibility import CompatibilityResolver
from sovereign_backend.runtime.errors import (
    ERR_RUNTIME_BUSY, ERR_RUNTIME_NO_CAPACITY, ERR_RUNTIME_NOT_INSTALLED,
    ERR_RUNTIME_MODEL_NOT_FOUND, ERR_RUNTIME_SOURCE_MISSING,
)
from sovereign_backend.runtime.models import (
    AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
    GenerateOnceRequest, GenerateOnceResult, RuntimeProfileOptions, RuntimeStatus,
)

__all__ = ["RuntimeCoordinator"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class RuntimeCoordinator:
    """Singleton runtime coordinator. One active execution at a time."""

    def __init__(
        self,
        db_path: Optional[Path] = None,
        busy_timeout_ms: int = 5000,
        registry: Optional[AdapterRegistry] = None,
    ) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._registry = registry or build_default_registry()
        self._resolver: Optional[CompatibilityResolver] = None
        if db_path:
            self._resolver = CompatibilityResolver(db_path, self._registry, busy_timeout_ms)

        self._execution_lock = threading.Lock()
        self._active_job_id: Optional[str] = None
        self._active_model_id: Optional[str] = None
        self._active_adapter_id: Optional[str] = None
        self._state = "available"
        self._warnings: list[str] = []

    def probe_all(self) -> list[AdapterProbeResult]:
        """Probe all adapters. Fast, non-blocking for each."""
        results = []
        for adapter in self._registry.all_adapters():
            try:
                result = adapter.probe()
                results.append(result)
                self._persist_adapter_state(adapter.adapter_id, result)
            except Exception as exc:
                logger.warning(
                    '{"event": "probe_error", "adapter": "%s", "error": "%s"}',
                    adapter.adapter_id, type(exc).__name__,
                )
                results.append(AdapterProbeResult(
                    adapter_id=adapter.adapter_id,
                    availability_state="not-installed",
                    error_code=type(exc).__name__,
                    probed_at=_now(),
                ))
        return results

    def list_adapters(self) -> list[AdapterInfo]:
        """Return safe adapter info list. No executable paths."""
        result = []
        for adapter in self._registry.all_adapters():
            # Read from DB if available
            db_state = self._get_adapter_db_state(adapter.adapter_id)
            result.append(AdapterInfo(
                adapter_id=adapter.adapter_id,
                display_name=adapter.display_name,
                adapter_version=adapter.adapter_version,
                availability_state=db_state.get("availability_state", "unknown") if db_state else "unknown",
                runtime_version=db_state.get("runtime_version") if db_state else None,
                supported_package_kinds=adapter.supported_package_kinds,
                supported_compute_hints=adapter.supported_compute_hints,
                last_probe_at=db_state.get("last_probe_at") if db_state else None,
                last_probe_error_code=db_state.get("last_probe_error_code") if db_state else None,
            ))
        return result

    def resolve_compatibility(
        self,
        model_id: str,
        adapter_id: Optional[str] = None,
        hardware_snapshot: Optional[dict] = None,
    ) -> list[ModelCompatibilityResult]:
        if self._resolver is None:
            return []
        return self._resolver.resolve(model_id, adapter_id, hardware_snapshot)

    def generate_once_sync(
        self,
        job_id: str,
        request: GenerateOnceRequest,
        adapter_id: str,
        ctx=None,
        profile_options: Optional[RuntimeProfileOptions] = None,
    ) -> GenerateOnceResult:
        """
        Execute one bounded generation synchronously.
        Enforces one active execution via lock.
        """
        acquired = self._execution_lock.acquire(blocking=False)
        if not acquired:
            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id=adapter_id,
                text="",
                finish_reason="runtime-error",
                runtime_warnings=["Runtime is busy. Another generation is in progress."],
            )

        self._active_job_id = job_id
        self._active_model_id = request.model_id
        self._active_adapter_id = adapter_id
        self._state = "busy"

        try:
            adapter = self._registry.get(adapter_id)
            if adapter is None:
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=adapter_id,
                    text="", finish_reason="runtime-error",
                    runtime_warnings=["Adapter not found."],
                )

            # Get private source path
            source_path = self._get_model_source_path(request.model_id)
            if source_path is None:
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=adapter_id,
                    text="", finish_reason="runtime-error",
                    runtime_warnings=["Model source path not found."],
                )

            # Dispatch to adapter
            from sovereign_backend.runtime.adapters.llama_cpp import LlamaCppAdapter
            from sovereign_backend.runtime.adapters.transformers import TransformersAdapter

            if isinstance(adapter, LlamaCppAdapter):
                return adapter._generate_once_internal(
                    job_id, request, source_path, ctx, profile_options
                )
            elif isinstance(adapter, TransformersAdapter):
                return adapter._generate_once_internal(
                    job_id, request, source_path, ctx, profile_options
                )
            else:
                return GenerateOnceResult(
                    job_id=job_id, model_id=request.model_id, adapter_id=adapter_id,
                    text="", finish_reason="runtime-error",
                    runtime_warnings=["Unknown adapter type."],
                )
        finally:
            self._active_job_id = None
            self._active_model_id = None
            self._active_adapter_id = None
            self._state = "available"
            self._execution_lock.release()

    def stop_current(self) -> bool:
        """Signal current execution to stop. Returns True if there was an active execution."""
        if self._active_job_id is None:
            return False
        # The job system handles cancellation via ExecutionContext
        logger.info('{"event": "runtime_stop_requested", "job_id": "%s"}', self._active_job_id)
        return True

    def get_status(self) -> RuntimeStatus:
        available = [
            a.adapter_id for a in self._registry.all_adapters()
        ]
        return RuntimeStatus(
            state=self._state,
            active_model_id=self._active_model_id,
            active_adapter_id=self._active_adapter_id,
            active_job_id=self._active_job_id,
            available_adapters=available,
            warnings=self._warnings,
        )

    def shutdown(self) -> None:
        """Release resources on backend shutdown."""
        self._state = "stopped"
        for adapter in self._registry.all_adapters():
            try:
                adapter.dispose()
            except Exception:
                pass
        logger.info('{"event": "runtime_coordinator_shutdown"}')

    def _get_model_source_path(self, model_id: str) -> Optional[str]:
        if self._db_path is None:
            return None
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT source_path_private FROM sovereign_model_sources "
                    "WHERE model_id=? LIMIT 1",
                    (model_id,),
                ).fetchone()
            return row[0] if row else None
        except Exception:
            return None

    def _persist_adapter_state(self, adapter_id: str, result: AdapterProbeResult) -> None:
        if self._db_path is None:
            return
        try:
            from sovereign_backend.database.transactions import write_transaction
            now = _now()
            adapter = self._registry.get(adapter_id)
            display_name = adapter.display_name if adapter else adapter_id
            version = adapter.adapter_version if adapter else "1.0"
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                existing = conn.execute(
                    "SELECT adapter_id FROM sovereign_runtime_adapters WHERE adapter_id=?",
                    (adapter_id,),
                ).fetchone()
                if existing:
                    conn.execute(
                        "UPDATE sovereign_runtime_adapters SET "
                        "availability_state=?, runtime_version=?, last_probe_at=?, "
                        "last_probe_error_code=?, revision=revision+1, updated_at=? "
                        "WHERE adapter_id=?",
                        (result.availability_state, result.runtime_version,
                         result.probed_at, result.error_code, now, adapter_id),
                    )
                else:
                    conn.execute(
                        "INSERT INTO sovereign_runtime_adapters "
                        "(adapter_id, display_name, adapter_version, availability_state, "
                        "runtime_version, last_probe_at, last_probe_error_code, "
                        "revision, created_at, updated_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)",
                        (adapter_id, display_name, version,
                         result.availability_state, result.runtime_version,
                         result.probed_at, result.error_code, now, now),
                    )
        except Exception as exc:
            logger.warning(
                '{"event": "adapter_persist_failed", "error": "%s"}', type(exc).__name__,
            )

    def _get_adapter_db_state(self, adapter_id: str) -> Optional[dict]:
        if self._db_path is None:
            return None
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                row = conn.execute(
                    "SELECT * FROM sovereign_runtime_adapters WHERE adapter_id=?",
                    (adapter_id,),
                ).fetchone()
            return dict(row) if row else None
        except Exception:
            return None
