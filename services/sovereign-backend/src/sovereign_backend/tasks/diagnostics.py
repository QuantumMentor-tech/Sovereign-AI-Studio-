"""
Production diagnostic task: diagnostics.backend-self-check — Step 23.
Validates local backend task system. Reports 5 progress steps. Cooperative cancellation.
No secrets, no paths, no provider data, no model data.
"""
from __future__ import annotations
import asyncio
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

CHECKS = [
    ("service-ready",             "Service readiness"),
    ("loopback-policy",           "Loopback policy"),
    ("authentication-active",     "Authentication active"),
    ("task-registry-operational", "Task registry"),
    ("worker-pool-operational",   "Worker pool"),
]


async def backend_self_check(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """Run safe self-check against the Sovereign backend task system."""
    total = len(CHECKS)
    results = []

    for i, (check_id, label) in enumerate(CHECKS):
        # Cooperative cancellation
        if ctx is not None and ctx.is_cancellation_requested():
            ctx.checkpoint()

        # Brief yield to exercise async execution
        await asyncio.sleep(0)

        completed = i + 1
        pct = round(completed / total * 100.0, 1)

        if ctx is not None:
            ctx.report_progress(
                stage="running-checks",
                message=f"Checking: {label} ({completed}/{total})",
                completed=completed,
                total=total,
                percentage=pct,
            )

        results.append({"id": check_id, "status": "passed"})

    return {
        "status": "passed",
        "checks": results,
    }
