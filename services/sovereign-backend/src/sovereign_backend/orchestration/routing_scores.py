"""
Deterministic weighted candidate scoring (Step 44).
Score range: 0 to 100. Ineligible candidates always score 0.0.
Policy blocks cannot be outweighed by score.
"""
from __future__ import annotations

SCORE_WEIGHTS: dict[str, float] = {
    "capability_match": 20.0,
    "privacy_preference": 20.0,
    "locality_preference": 20.0,
    "availability": 10.0,
    "context_fit": 10.0,
    "resource_fit": 5.0,
    "cost_fit": 5.0,
    "user_preference": 5.0,
    "latency_expectation": 2.5,
    "confidence": 2.5,
}


def compute_candidate_score(
    *,
    eligible: bool,
    is_local: bool,
    capability_ratio: float,
    explicit_local_preference: bool,
    explicit_provider_match: bool,
    context_fits: bool,
    resource_fits: bool,
    cost_free_or_within_budget: bool,
    confidence_level: str,
) -> tuple[float, dict[str, float]]:
    if not eligible:
        return 0.0, {k: 0.0 for k in SCORE_WEIGHTS}

    breakdown = {
        "capability_match": round(SCORE_WEIGHTS["capability_match"] * max(0.0, min(1.0, capability_ratio)), 2),
        "privacy_preference": SCORE_WEIGHTS["privacy_preference"] if is_local else 8.0,
        "locality_preference": SCORE_WEIGHTS["locality_preference"] if is_local else (0.0 if explicit_local_preference else 6.0),
        "availability": SCORE_WEIGHTS["availability"],
        "context_fit": SCORE_WEIGHTS["context_fit"] if context_fits else 2.0,
        "resource_fit": SCORE_WEIGHTS["resource_fit"] if resource_fits else 1.0,
        "cost_fit": SCORE_WEIGHTS["cost_fit"] if cost_free_or_within_budget else 1.0,
        "user_preference": SCORE_WEIGHTS["user_preference"] if explicit_provider_match else (3.0 if is_local and explicit_local_preference else 0.0),
        "latency_expectation": SCORE_WEIGHTS["latency_expectation"] if is_local else 1.5,
        "confidence": SCORE_WEIGHTS["confidence"] if confidence_level == "high" else (1.5 if confidence_level == "medium" else 0.5),
    }
    total = round(min(100.0, sum(breakdown.values())), 2)
    return total, breakdown
