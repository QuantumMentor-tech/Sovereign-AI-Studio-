"""
Independent-review package builder for high and critical risk tasks in Step 65.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.coding_agent.models import (
    CodingChangeItem,
    CodingPlanRecord,
    CodingReviewRecord,
    CodingRiskCategory,
    CodingTaskRecord,
    CodingTestRunRecord,
)


def build_independent_review_package(
    *,
    task: CodingTaskRecord,
    plan: CodingPlanRecord | None,
    changes: list[CodingChangeItem],
    test_runs: list[CodingTestRunRecord],
) -> CodingReviewRecord | None:
    if task.risk_category not in (CodingRiskCategory.HIGH, CodingRiskCategory.CRITICAL):
        return None

    pkg: dict[str, Any] = {
        "approved_plan_id": plan.plan_id if plan else None,
        "changed_files": [c.relative_path for c in changes],
        "diffs": [{"path": c.relative_path, "diff": c.diff_text} for c in changes],
        "test_results": [t.summary for t in test_runs],
        "security_impact": plan.revision.security_impact if plan else "",
        "ui_evidence": "verified" if not any(c.relative_path.endswith(".tsx") for c in changes) else "required",
        "migration_evidence": plan.revision.data_impact if plan else "",
        "dependency_evidence": plan.revision.dependency_impact if plan else "",
        "known_limitations": task.limitations,
        "rollback": task.rollback_note,
        "open_questions": [],
        "isolated_context": True,
    }
    return CodingReviewRecord(
        review_id=f"cirev-{uuid.uuid4().hex[:12]}",
        task_id=task.task_id,
        review_kind="independent_review_package",
        checklist={"isolated_reviewer_required": True},
        uncertainty_notes=["Awaiting independent human or isolated reviewer sign-off."],
        independent_package=pkg,
        self_approved=False,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
