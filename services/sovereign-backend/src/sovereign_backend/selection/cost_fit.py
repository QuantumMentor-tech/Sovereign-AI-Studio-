"""
Cost-fit evaluator (Step 47).
"""
from __future__ import annotations

from sovereign_backend.selection.models import CostFitState


def evaluate_cost_fit(
    *,
    is_local: bool,
    budget_allowed: bool,
    budget_blocked_reasons: list[str],
    budget_warnings: list[str],
    cost_confidence: str,
) -> tuple[CostFitState, list[str]]:
    if is_local:
        return "not-applicable", []
    if not budget_allowed or budget_blocked_reasons:
        return "hard-limit-blocked", list(budget_blocked_reasons)
    if cost_confidence == "unknown":
        return "cost-unknown", ["Estimated cost is unknown."]
    if budget_warnings:
        return "soft-limit-warning", list(budget_warnings)
    return "within-budget", []
