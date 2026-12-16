"""
Test-failure classification and repair-guidance helper for Step 65.
"""
from __future__ import annotations

from sovereign_backend.agents.coding_agent.models import CodingTestRunRecord


def analyze_test_run(run: CodingTestRunRecord) -> dict[str, object]:
    if run.failed_count == 0:
        return {
            "status": "all_passed",
            "classification": "none",
            "can_retry": False,
        }
    classification = "introduced" if run.introduced_failures > 0 else "pre_existing"
    return {
        "status": "failed",
        "classification": classification,
        "command_profile": run.command_profile,
        "summary": run.summary,
        "can_retry": run.retry_count < 2,
    }
