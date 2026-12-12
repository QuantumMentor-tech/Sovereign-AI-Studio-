"""
Step output persistence and supersession helpers for Step 49.
"""
from __future__ import annotations

from sovereign_backend.execution.models import (
    MAX_OUTPUTS_PER_RUN,
    MAX_TOTAL_OUTPUT_BYTES_PER_RUN,
    ExecutionStepOutputRecord,
)


class OutputQuotaError(ValueError):
    """Raised when persisting an output would exceed per-run output count or byte limits."""


def check_run_output_quota(
    existing_outputs_count: int,
    existing_total_bytes: int,
    new_output_bytes: int,
) -> None:
    if existing_outputs_count >= MAX_OUTPUTS_PER_RUN:
        raise OutputQuotaError(
            f"Execution run output count limit ({MAX_OUTPUTS_PER_RUN}) reached."
        )
    if existing_total_bytes + new_output_bytes > MAX_TOTAL_OUTPUT_BYTES_PER_RUN:
        raise OutputQuotaError(
            f"Execution run total output bytes would exceed 4 MiB ({MAX_TOTAL_OUTPUT_BYTES_PER_RUN} bytes)."
        )


def collect_active_outputs_by_step(
    outputs: list[ExecutionStepOutputRecord],
) -> dict[str, str]:
    active: dict[str, str] = {}
    for out in outputs:
        if out.is_active and not out.rolled_back:
            active[out.plan_step_id] = out.content_text
    return active
