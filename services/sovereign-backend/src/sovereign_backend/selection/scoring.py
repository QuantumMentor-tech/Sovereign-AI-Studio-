"""
Versioned deterministic scoring engine (Step 47).
Policy and eligibility always outrank score; ineligible candidates score 0.0.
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

FACTOR_WEIGHTS: dict[str, float] = {
    "capability_fit": 20.0,
    "privacy_fit": 20.0,
    "locality_preference": 15.0,
    "context_fit": 15.0,
    "availability": 10.0,
    "resource_fit": 8.0,
    "cost_fit": 5.0,
    "confidence": 5.0,
    "latency_expectation": 2.0,
}


def score_candidate(
    *,
    eligible: bool,
    is_local: bool,
    local_only: bool,
    capability_match: CapabilityMatchState,
    context_fit: ContextFitState,
    resource_fit: ResourceFitState,
    privacy_fit: PrivacyFitState,
    cost_fit: CostFitState,
    confidence: SelectionConfidence,
) -> tuple[float, dict[str, float]]:
    if not eligible:
        return 0.0, {k: 0.0 for k in FACTOR_WEIGHTS}

    breakdown = {
        "capability_fit": FACTOR_WEIGHTS["capability_fit"]
        if capability_match == "matched"
        else (10.0 if capability_match == "partially-matched" else 0.0),
        "privacy_fit": FACTOR_WEIGHTS["privacy_fit"]
        if privacy_fit == "local"
        else (14.0 if privacy_fit == "external-approved" else 6.0),
        "locality_preference": FACTOR_WEIGHTS["locality_preference"]
        if is_local
        else (0.0 if local_only else 5.0),
        "context_fit": FACTOR_WEIGHTS["context_fit"]
        if context_fit == "fits"
        else (10.0 if context_fit == "fits-with-warning" else 4.0),
        "availability": FACTOR_WEIGHTS["availability"],
        "resource_fit": FACTOR_WEIGHTS["resource_fit"]
        if resource_fit == "safe"
        else (4.0 if resource_fit in ("warning", "unknown") else 0.0),
        "cost_fit": FACTOR_WEIGHTS["cost_fit"]
        if cost_fit in ("not-applicable", "within-budget")
        else 2.0,
        "confidence": FACTOR_WEIGHTS["confidence"]
        if confidence == "high"
        else (3.0 if confidence == "medium" else 1.0),
        "latency_expectation": FACTOR_WEIGHTS["latency_expectation"] if is_local else 1.0,
    }
    return round(min(100.0, sum(breakdown.values())), 2), breakdown
