"""
Logical and transactional rollback helpers for Step 49.
"""
from __future__ import annotations

from sovereign_backend.execution.models import ExecutionRunStepRecord


class RollbackValidationError(ValueError):
    """Raised when rollback scope or state is invalid."""


def select_steps_for_rollback(
    steps: list[ExecutionRunStepRecord],
    *,
    scope: str,
    target_step_id: str | None,
) -> list[ExecutionRunStepRecord]:
    if scope not in {"full-run", "from-step"}:
        raise RollbackValidationError(f"Unsupported rollback scope '{scope}'.")
    ordered = sorted(steps, key=lambda s: s.step_order)
    if scope == "full-run":
        return ordered
    if not target_step_id:
        raise RollbackValidationError("target_step_id is required when scope is 'from-step'.")
    matched_order: int | None = None
    for s in ordered:
        if s.plan_step_id == target_step_id or s.execution_step_id == target_step_id:
            matched_order = s.step_order
            break
    if matched_order is None:
        raise RollbackValidationError(f"Target step '{target_step_id}' not found in execution run.")
    return [s for s in ordered if s.step_order >= matched_order]
