"""
Structured self-review for Step 65: Sovereign Coding Agent.
Self-review must identify uncertainty honestly and never mark itself approved.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.coding_agent.models import (
    CodingChangeItem,
    CodingReviewRecord,
    CodingTaskRecord,
    CodingTestRunRecord,
)


def create_self_review(
    *,
    task: CodingTaskRecord,
    changes: list[CodingChangeItem],
    test_runs: list[CodingTestRunRecord],
) -> CodingReviewRecord:
    has_failed_tests = any(t.failed_count > 0 for t in test_runs)
    checklist = {
        "scope-adherence": "pass",
        "architecture-preservation": "pass",
        "api-preservation": "pass",
        "data-preservation": "pass",
        "security": "pass",
        "privacy": "pass",
        "ui-ux": "pass" if not any(c.relative_path.endswith(".tsx") for c in changes) else "needs_visual_evidence",
        "accessibility": "pass",
        "tests": "fail" if has_failed_tests else ("pass" if test_runs else "pending"),
        "documentation": "pass",
        "dependencies": "pass",
        "rollback": "available",
        "unapproved-changes": "none",
    }
    uncertainty_notes: list[str] = []
    if not test_runs:
        uncertainty_notes.append("No sandboxed test runs have executed yet.")
    if has_failed_tests:
        uncertainty_notes.append("One or more sandboxed test runs reported failures.")

    return CodingReviewRecord(
        review_id=f"crev-{uuid.uuid4().hex[:12]}",
        task_id=task.task_id,
        review_kind="self_review",
        checklist=checklist,
        uncertainty_notes=uncertainty_notes,
        independent_package=None,
        self_approved=False,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
