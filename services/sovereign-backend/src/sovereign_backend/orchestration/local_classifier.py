"""
Optional Local-Model Classifier boundary (Step 44).
- NEVER calls external providers.
- Only runs when explicitly enabled, a local classifier callback is provided,
  and the request has no unresolved secret-like content.
- Strictly validates JSON output to allowed schema fields only.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from sovereign_backend.orchestration.intent_registry import INTENT_CATEGORIES, validate_intent_subtype
from sovereign_backend.orchestration.models import (
    AmbiguityState,
    ComplexityBand,
    ConfidenceLevel,
    IntentCategory,
)


@dataclass(slots=True)
class LocalClassifierOutput:
    primary_intent: IntentCategory
    intent_subtype: str | None
    complexity_band: ComplexityBand
    ambiguity_state: AmbiguityState
    capabilities: list[str]
    confidence: ConfidenceLevel


_VALID_INTENTS = frozenset(INTENT_CATEGORIES)
_VALID_COMPLEXITY = frozenset({"simple", "moderate", "complex", "multi-stage", "unknown"})
_VALID_AMBIGUITY = frozenset(
    {"clear", "minor-ambiguity", "clarification-recommended", "clarification-required"}
)
_VALID_CONFIDENCE = frozenset({"high", "medium", "low", "unknown"})


def run_optional_local_classifier(
    *,
    request_text: str,
    has_secret_findings: bool,
    local_classifier_fn: Callable[[str], dict[str, object] | None] | None = None,
) -> LocalClassifierOutput | None:
    if local_classifier_fn is None or has_secret_findings:
        return None
    raw = local_classifier_fn(request_text)
    if not isinstance(raw, dict):
        return None

    intent_raw = str(raw.get("intent", "unknown"))
    if intent_raw not in _VALID_INTENTS:
        return None

    complexity_raw = str(raw.get("complexity", "unknown"))
    complexity: ComplexityBand = (
        complexity_raw if complexity_raw in _VALID_COMPLEXITY else "unknown"  # type: ignore[assignment]
    )

    ambiguity_raw = str(raw.get("ambiguity", "minor-ambiguity"))
    ambiguity: AmbiguityState = (
        ambiguity_raw if ambiguity_raw in _VALID_AMBIGUITY else "minor-ambiguity"  # type: ignore[assignment]
    )

    conf_raw = str(raw.get("confidence", "low"))
    confidence: ConfidenceLevel = (
        conf_raw if conf_raw in _VALID_CONFIDENCE else "low"  # type: ignore[assignment]
    )

    caps_raw = raw.get("capabilities", [])
    caps = [str(c) for c in caps_raw] if isinstance(caps_raw, list) else []

    return LocalClassifierOutput(
        primary_intent=intent_raw,  # type: ignore[arg-type]
        intent_subtype=validate_intent_subtype(
            str(raw["subtype"]) if raw.get("subtype") else None
        ),
        complexity_band=complexity,
        ambiguity_state=ambiguity,
        capabilities=caps[:20],
        confidence=confidence,
    )
