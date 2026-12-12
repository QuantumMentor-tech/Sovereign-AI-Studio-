"""
Recovery checkpoint construction and restart orphan recovery for Step 49.
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.execution.models import (
    ExecutionRecoveryCheckpointRecord,
    ExecutionRunRecord,
    ExecutionRunStepRecord,
)


def build_recovery_snapshot(
    run: ExecutionRunRecord,
    steps: list[ExecutionRunStepRecord],
    *,
    last_completed_step_id: str | None,
    next_plan_step_id: str | None,
    outcome_unknown_flag: bool = False,
) -> tuple[str, str]:
    run_snapshot = {
        "execution_run_id": run.execution_run_id,
        "plan_id": run.plan_id,
        "plan_revision": run.plan_revision,
        "state": run.state,
        "completed_steps": run.completed_steps,
        "total_steps": run.total_steps,
        "total_retries": run.total_retries,
        "outcome_unknown_warning": run.outcome_unknown_warning or outcome_unknown_flag,
    }
    step_states = [
        {
            "execution_step_id": s.execution_step_id,
            "plan_step_id": s.plan_step_id,
            "state": s.state,
            "result_state": s.result_state,
            "active_output_id": s.active_output_id,
        }
        for s in steps
    ]
    return json.dumps(run_snapshot), json.dumps(step_states)


def build_recovery_options(
    run: ExecutionRunRecord,
    steps: list[ExecutionRunStepRecord],
    checkpoints: list[ExecutionRecoveryCheckpointRecord],
) -> dict[str, Any]:
    can_resume = run.state in {"interrupted", "paused-for-human"}
    can_rollback = run.state in {"completed", "failed", "cancelled", "interrupted", "paused-for-human"}
    latest = checkpoints[-1] if checkpoints else None
    pending_steps = [s.plan_step_id for s in steps if s.state in {"pending", "ready", "waiting-human"}]
    return {
        "execution_run_id": run.execution_run_id,
        "state": run.state,
        "can_resume": can_resume,
        "can_rollback": can_rollback,
        "can_terminate": run.state in {"queued", "validating", "running", "paused-for-human", "interrupted"},
        "outcome_unknown_warning": run.outcome_unknown_warning,
        "interrupted_reason": run.interrupted_reason,
        "latest_checkpoint_id": latest.recovery_checkpoint_id if latest else None,
        "next_plan_step_id": latest.next_plan_step_id if latest else (pending_steps[0] if pending_steps else None),
        "pending_step_ids": pending_steps,
    }
