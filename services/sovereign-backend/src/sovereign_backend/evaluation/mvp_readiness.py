"""
MVP readiness assessment for Step 70 (first practical MVP milestone).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.models import GateStatus, MvpDecision
from sovereign_backend.evaluation.registry import load_all_six_manifests


def assess_mvp_readiness(
    *,
    run_id: str | None,
    gates: list[dict[str, Any]],
    open_critical_findings: list[dict[str, Any]],
    approved_waivers: list[dict[str, Any]],
) -> dict[str, Any]:
    manifests = load_all_six_manifests()
    all_failed = [g for g in gates if g["status"] == GateStatus.FAILED.value]

    if not gates or len(manifests) != 6:
        decision = MvpDecision.NOT_READY
        phase_11_status = "incomplete"
    elif open_critical_findings or all_failed:
        decision = MvpDecision.NOT_READY
        phase_11_status = "blocked"
    elif approved_waivers:
        decision = MvpDecision.READY_WITH_NONCRITICAL_WAIVERS
        phase_11_status = "complete"
    else:
        decision = MvpDecision.READY
        phase_11_status = "complete"

    return {
        "assessment_id": f"mvp-{uuid.uuid4().hex[:12]}",
        "run_id": run_id,
        "phase_11_status": phase_11_status,
        "six_agents_validated": len(manifests) == 6,
        "final_decision": decision.value,
        "blocking_findings": open_critical_findings,
        "approved_waivers": approved_waivers,
        "gates": {g["gate_name"]: g["status"] for g in gates},
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
