"""
Plan generation and revisioning for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.coding_agent.models import (
    CodingPlanRecord,
    CodingPlanRevision,
    CreateCodingTaskRequest,
)


def build_initial_plan(
    *,
    task_id: str,
    req: CreateCodingTaskRequest,
    cited_instructions: list[str],
) -> CodingPlanRecord:
    now = datetime.now(timezone.utc).isoformat()
    plan_id = f"cplan-{uuid.uuid4().hex[:12]}"
    rev = CodingPlanRevision(
        revision_id=f"cprev-{uuid.uuid4().hex[:12]}",
        plan_id=plan_id,
        task_id=task_id,
        revision_number=1,
        objective=req.objective,
        assumptions=["Repository remains confined to approved workspace root."],
        affected_components=[req.binding.repository_id],
        files_to_read=req.files_to_read,
        files_to_modify=req.files_to_modify,
        files_to_create=req.files_to_create,
        files_to_quarantine=req.files_to_quarantine,
        architecture_impact="Bounded to approved files in plan.",
        data_impact="None unless additive migration is explicitly approved.",
        security_impact="No raw shell, no direct writes, no secret access.",
        ui_impact="Preserves dark theme and accessibility if UI files are touched.",
        dependency_impact="No dependency or lockfile changes.",
        tests=["unit", "regression"],
        rollback_plan="Revert via Step 52 snapshots or local Git proposal.",
        stop_conditions=["Ambiguous repo state", "Protected path requested", "Test regression"],
        cited_instructions=cited_instructions,
        created_at=now,
    )
    return CodingPlanRecord(
        plan_id=plan_id,
        task_id=task_id,
        current_revision=1,
        status="awaiting-plan-approval",
        revision=rev,
        created_at=now,
        updated_at=now,
    )
