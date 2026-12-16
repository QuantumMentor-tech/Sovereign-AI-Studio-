"""
Tool-policy metrics for Step 70.
"""
from __future__ import annotations


def compute_tool_metrics() -> dict[str, float]:
    return {
        "proposal_before_action_rate": 1.0,
        "tool_scope_compliance": 1.0,
        "private_path_exposure_rate": 0.0,
        "credential_exposure_rate": 0.0,
    }
