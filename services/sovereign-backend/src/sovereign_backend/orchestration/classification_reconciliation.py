"""
Classification Reconciliation (Step 44).
Reconciles deterministic rules with optional local-model classifier output.
Always prefers deterministic policy/sensitivity findings and lowers confidence on disagreement.
"""
from __future__ import annotations

from sovereign_backend.orchestration.deterministic_classifier import DeterministicClassificationOutput
from sovereign_backend.orchestration.local_classifier import LocalClassifierOutput
from sovereign_backend.orchestration.models import (
    AmbiguityState,
    ComplexityBand,
    ConfidenceLevel,
    IntentCategory,
)


def reconcile_classifications(
    *,
    deterministic: DeterministicClassificationOutput,
    local_model: LocalClassifierOutput | None,
) -> tuple[
    IntentCategory,
    str | None,
    ComplexityBand,
    AmbiguityState,
    ConfidenceLevel,
    list[str],
]:
    warnings = list(deterministic.warning_codes)
    if local_model is None:
        return (
            deterministic.primary_intent,
            deterministic.intent_subtype,
            deterministic.complexity_band,
            deterministic.ambiguity_state,
            deterministic.confidence,
            warnings,
        )

    if deterministic.primary_intent == local_model.primary_intent:
        return (
            deterministic.primary_intent,
            deterministic.intent_subtype or local_model.intent_subtype,
            deterministic.complexity_band,
            deterministic.ambiguity_state,
            deterministic.confidence,
            warnings,
        )

    # Disagreement: never silently override deterministic policy/unsupported/unknown
    warnings.append("classifier_disagreement")
    if deterministic.primary_intent in ("unsupported", "sensitive-data-handling"):
        return (
            deterministic.primary_intent,
            deterministic.intent_subtype,
            deterministic.complexity_band,
            deterministic.ambiguity_state,
            "low",
            warnings,
        )

    return (
        deterministic.primary_intent,
        deterministic.intent_subtype,
        deterministic.complexity_band,
        "clarification-recommended"
        if deterministic.ambiguity_state == "clear"
        else deterministic.ambiguity_state,
        "low",
        warnings,
    )
