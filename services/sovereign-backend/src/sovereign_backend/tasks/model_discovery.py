"""
Production task: models.discover-local — Step 32.
Runs a bounded model discovery scan via the job system.
Cooperative cancellation. Progress reporting. No private paths in results.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

logger = logging.getLogger(__name__)


async def discover_local_models(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """
    Discover local model files/directories.

    Parameters (injected by Electron main via private token):
      run_id: str           — pre-created discovery run ID
      source_path: str      — private path resolved from token (backend-internal only)
      source_kind: str      — "single-file" or "directory"
      db_path: str          — database path (from app state)

    Returns safe summary (no private paths).
    """
    run_id = parameters.get("run_id", "")
    source_path_str = parameters.get("source_path", "")
    source_kind = parameters.get("source_kind", "directory")
    db_path_str = parameters.get("db_path", "")

    if not run_id or not source_path_str or not db_path_str:
        return {"status": "failed", "error": "Missing required parameters"}

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    source_path = Path(source_path_str)
    db_path = Path(db_path_str)

    if ctx:
        ctx.report_progress(
            stage="validating-source",
            message="Validating discovery source…",
            completed=0, total=5, percentage=0,
        )

    if ctx and ctx.is_cancellation_requested():
        return {"status": "cancelled"}

    try:
        from sovereign_backend.model_discovery.service import ModelDiscoveryService
        svc = ModelDiscoveryService(db_path=db_path)
        result = svc.run_discovery(
            run_id=run_id,
            source_path=source_path,
            source_kind=source_kind,
            ctx=ctx,
        )
        return result
    except Exception as exc:
        logger.error(
            '{"event": "discovery_task_error", "run_id": "%s", "error_type": "%s"}',
            run_id, type(exc).__name__,
        )
        return {
            "status": "failed",
            "error_type": type(exc).__name__,
            "run_id": run_id,
        }
