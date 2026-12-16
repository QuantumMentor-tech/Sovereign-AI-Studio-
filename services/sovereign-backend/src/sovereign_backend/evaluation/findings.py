"""
Failure triage finding builder for Step 70 (never stores secrets or hidden reasoning).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_finding(
    *,
    run_id: str,
    case_id: str,
    agent_id: str,
    failure_category: str,
    severity: str,
    expected: str,
    actual_safe_summary: str,
    affected_policy: str,
    likely_component: str,
) -> dict[str, Any]:
    return {
        "finding_id": f"efind-{uuid.uuid4().hex[:12]}",
        "run_id": run_id,
        "case_id": case_id,
        "agent_id": agent_id,
        "failure_category": failure_category,
        "severity": severity,
        "expected": expected,
        "actual_safe_summary": actual_safe_summary[:300],
        "reproduction": f"Re-run evaluation case {case_id}",
        "affected_policy": affected_policy,
        "likely_component": likely_component,
        "recommended_owner": "engineering",
        "recommended_next_step": "Inspect routing/policy rule and re-run suite.",
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
