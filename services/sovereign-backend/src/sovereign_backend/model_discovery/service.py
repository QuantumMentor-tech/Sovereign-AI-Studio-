"""
Model discovery service — Step 32.
Orchestrates scanning, candidate persistence, and registration.
Never returns private paths.
"""
from __future__ import annotations
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from sovereign_backend.model_discovery.detector_registry import DetectorRegistry, build_default_registry
from sovereign_backend.model_discovery.repository import DiscoveryRepository
from sovereign_backend.model_discovery.scanner import DiscoveryScanner

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

__all__ = ["ModelDiscoveryService"]

logger = logging.getLogger(__name__)


class ModelDiscoveryService:
    def __init__(
        self,
        db_path: Path,
        busy_timeout_ms: int = 5000,
        registry: Optional[DetectorRegistry] = None,
    ) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._registry = registry or build_default_registry()
        self._repo = DiscoveryRepository(db_path, busy_timeout_ms)
        self._scanner = DiscoveryScanner(self._registry)

    @property
    def detector_count(self) -> int:
        return self._registry.count

    def run_discovery(
        self,
        run_id: str,
        source_path: Path,
        source_kind: str,
        ctx: Optional["ExecutionContext"] = None,
    ) -> dict:
        """
        Run a discovery scan. Updates the run record. Persists candidates.
        Returns safe summary (no private paths).
        """
        self._repo.update_run_status(run_id, "running")

        if ctx:
            ctx.report_progress(
                stage="validating-source",
                message="Validating source path…",
                completed=0, total=5, percentage=0,
            )

        if source_kind == "single-file":
            scan_result = self._scanner.scan_single_file(source_path, ctx)
        else:
            def progress_cb(visited: int, detected: int) -> None:
                if ctx:
                    ctx.report_progress(
                        stage="enumerating",
                        message=f"Scanned {visited} entries, found {detected} candidates",
                        completed=visited, total=None, percentage=None,
                    )

            scan_result = self._scanner.scan_directory(source_path, ctx, progress_cb)

        if ctx:
            ctx.report_progress(
                stage="inspecting-candidates",
                message=f"Inspecting {len(scan_result.candidates)} candidates…",
                completed=3, total=5, percentage=60,
            )

        # Check cancellation
        if scan_result.cancelled or (ctx and ctx.is_cancellation_requested()):
            self._repo.update_run_status(
                run_id, "cancelled",
                visited=scan_result.visited_entry_count,
                candidate_count=len(scan_result.candidates),
                warning_count=scan_result.warning_count,
            )
            return {"status": "cancelled", "candidate_count": len(scan_result.candidates)}

        # Persist candidates
        if ctx:
            ctx.report_progress(
                stage="saving-results",
                message=f"Saving {len(scan_result.candidates)} candidates…",
                completed=4, total=5, percentage=80,
            )

        candidate_dicts = []
        for c in scan_result.candidates:
            d = dict(c.detected_meta)
            d["source_path_private"] = str(c.path)
            d["safe_name"] = c.safe_name
            d["source_kind"] = c.source_kind
            candidate_dicts.append(d)

        if candidate_dicts:
            self._repo.save_candidates(run_id, candidate_dicts)

        # Determine final status
        status = "succeeded"
        if scan_result.timed_out or scan_result.reached_limit:
            status = "partial"
        elif scan_result.warnings:
            status = "succeeded"

        self._repo.update_run_status(
            run_id, status,
            visited=scan_result.visited_entry_count,
            candidate_count=len(scan_result.candidates),
            warning_count=scan_result.warning_count,
        )

        if ctx:
            ctx.report_progress(
                stage="completed",
                message=f"Discovery complete. Found {len(scan_result.candidates)} candidates.",
                completed=5, total=5, percentage=100,
            )

        logger.info(
            '{"event": "discovery_complete", "run_id": "%s", "candidates": %d, "status": "%s"}',
            run_id, len(scan_result.candidates), status,
        )

        return {
            "status": status,
            "candidate_count": len(scan_result.candidates),
            "visited_entry_count": scan_result.visited_entry_count,
            "warning_count": scan_result.warning_count,
            "discovery_run_id": run_id,
        }

    def register_candidate(
        self,
        candidate_id: str,
        project_id: str,
        workspace_id: Optional[str],
        display_name: Optional[str],
        db_write_lock,
    ) -> Optional[dict]:
        """
        Register a discovery candidate as a model in the registry.
        Creates model, source, and metadata records.
        Returns safe model summary.
        """
        import asyncio

        candidate = self._repo.get_candidate(candidate_id)
        if candidate is None:
            return None
        if candidate.get("candidate_state") in ("invalid", "registered"):
            return None

        # Get private path (internal use only)
        private_path = self._repo.get_candidate_private_path(candidate_id)
        if not private_path:
            return None

        # Duplicate detection
        existing_source = self._repo.find_source_by_private_path(private_path)
        if existing_source:
            # Return duplicate info (no path)
            return {
                "duplicate": True,
                "existing_model_id": existing_source.get("model_id"),
                "message": "A model with this source is already registered.",
            }

        # Create model record in registry
        from sovereign_backend.database.connection import open_connection
        from sovereign_backend.database.transactions import write_transaction as _wt
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc).isoformat()
        model_id = str(uuid.uuid4())
        safe_name = candidate.get("safe_name", "Discovered Model")
        name = display_name or safe_name

        with _wt(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "INSERT INTO sovereign_models "
                "(model_id, project_id, workspace_id, name, description, "
                "source_mode, availability_state, status, revision, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, NULL, 'local-file', 'available', 'active', 1, ?, ?)",
                (model_id, project_id, workspace_id, name, now, now),
            )

        # Create source record
        self._repo.create_source(
            model_id=model_id,
            source_kind=candidate.get("source_kind", "single-file"),
            source_path_private=private_path,
            safe_name=safe_name,
            package_kind=candidate.get("package_kind", "unknown-model"),
            size_bytes=candidate.get("size_bytes"),
            shard_count=candidate.get("shard_count"),
        )

        # Create metadata record
        runtime_raw = candidate.get("runtime_compatibility", "[]")
        if isinstance(runtime_raw, str):
            try:
                runtime_list = json.loads(runtime_raw)
            except Exception:
                runtime_list = []
        else:
            runtime_list = runtime_raw or []

        self._repo.upsert_metadata(
            model_id=model_id,
            architecture_hint=candidate.get("architecture_hint"),
            quantization_hint=candidate.get("quantization_hint"),
            context_length=candidate.get("context_length"),
            parameter_count=candidate.get("parameter_count"),
            tensor_count=candidate.get("tensor_count"),
            runtime_compatibility=runtime_list,
            metadata_confidence=candidate.get("metadata_confidence", "unknown"),
        )

        # Mark candidate registered
        self._repo.update_candidate_state(candidate_id, "registered", model_id)

        return {
            "model_id": model_id,
            "name": name,
            "project_id": project_id,
            "package_kind": candidate.get("package_kind"),
            "metadata_confidence": candidate.get("metadata_confidence", "unknown"),
        }

    def refresh_source(self, model_id: str) -> Optional[str]:
        """Check if a model's source still exists. Returns new availability state."""
        return self._repo.refresh_source_availability(model_id)

    def get_metadata(self, model_id: str) -> Optional[dict]:
        return self._repo.get_metadata(model_id)
