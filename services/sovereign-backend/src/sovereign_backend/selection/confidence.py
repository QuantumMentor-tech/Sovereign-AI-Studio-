"""
Selection confidence calculation & evidence builder (Step 47).
"""
from __future__ import annotations

from sovereign_backend.selection.models import (
    CapabilityMatchState,
    ContextFitState,
    CostFitState,
    PrivacyFitState,
    ResourceFitState,
    SelectionConfidence,
)


def compute_selection_confidence(
    *,
    eligible: bool,
    capability_match: CapabilityMatchState,
    context_fit: ContextFitState,
    resource_fit: ResourceFitState,
    privacy_fit: PrivacyFitState,
    cost_fit: CostFitState,
    has_critical_warnings: bool,
) -> SelectionConfidence:
    if not eligible:
        return "low"
    if (
        capability_match == "matched"
        and context_fit == "fits"
        and resource_fit in ("safe", "unknown")
        and privacy_fit in ("local", "external-approved")
        and cost_fit in ("not-applicable", "within-budget")
        and not has_critical_warnings
    ):
        return "high"
    if context_fit == "unknown" or capability_match == "partially-matched":
        return "medium" if not has_critical_warnings else "low"
    return "medium"
