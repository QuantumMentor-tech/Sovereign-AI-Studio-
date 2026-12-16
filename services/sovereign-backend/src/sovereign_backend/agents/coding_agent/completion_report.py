"""
Completion-report builder for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.coding_agent.models import (
    CodingChangeItem,
    CodingChangeStatus,
    CodingCompletionReport,
    CodingTaskRecord,
    CodingTaskState,
    CodingTestRunRecord,
)


def build_completion_report(
    *,
    task: CodingTaskRecord,
    changes: list[CodingChangeItem],
    test_runs: list[CodingTestRunRecord],
    git_proposals: list[dict[str, Any]],
) -> CodingCompletionReport:
    applied_or_approved = [
        c.relative_path
        for c in changes
        if c.status in (CodingChangeStatus.APPROVED, CodingChangeStatus.APPLIED)
    ]
    has_failures = any(t.failed_count > 0 for t in test_runs)
    state = (
        CodingTaskState.COMPLETED_WITH_WARNINGS
        if (has_failures or task.warnings)
        else CodingTaskState.COMPLETED
    )
    return CodingCompletionReport(
        report_id=f"crep-{uuid.uuid4().hex[:12]}",
        task_id=task.task_id,
        summary=(
            f"Coding task '{task.objective[:100]}' finished with {len(applied_or_approved)} "
            f"approved/applied change(s) and {len(test_runs)} sandboxed test run(s)."
        ),
        changed_files=applied_or_approved,
        test_run_ids=[t.test_run_id for t in test_runs],
        git_proposals=git_proposals,
        warnings=task.warnings,
        limitations=task.limitations,
        rollback_note=task.rollback_note or "Use Step 52 snapshots or local Git revert proposal.",
        state=state,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
