"""
Versioned static registry for observability event categories, severities, and
strict safe-attribute allowlist.
"""
from __future__ import annotations

import json
from typing import Any

from sovereign_backend.observability.models import (
    EVENT_CATEGORIES,
    EVENT_SEVERITIES,
    MAX_ATTRIBUTE_KEY_CHARS,
    MAX_EVENT_ATTRIBUTES,
    MAX_SAFE_SUMMARY_CHARS,
    MAX_SERIALIZED_EVENT_BYTES,
    MAX_STRING_ATTRIBUTE_CHARS,
)

REGISTRY_VERSION = "1.0"

ALLOWED_ATTRIBUTE_KEYS: frozenset[str] = frozenset({
    "intent_category",
    "complexity_band",
    "sensitivity_category",
    "route_type",
    "agent_id",
    "agent_version",
    "skill_id",
    "skill_version",
    "target_kind",
    "provider_id",
    "provider_model_id",
    "local_model_id",
    "model_profile_id",
    "decision_state",
    "approval_gate_kind",
    "permission_names",
    "risk_level",
    "execution_state",
    "attempt_number",
    "retry_reason",
    "fallback_trigger",
    "duration_ms",
    "token_count_input",
    "token_count_output",
    "estimated_cost",
    "cost_confidence",
    "safe_failure_code",
    "revision",
})


class EventValidationError(ValueError):
    """Raised when an observability event violates schema, allowlist, or size limits."""


def validate_event_envelope(
    *,
    event_category: str,
    severity: str,
    safe_summary: str,
    attributes: dict[str, Any],
) -> tuple[str, str]:
    if event_category not in EVENT_CATEGORIES:
        raise EventValidationError(f"Unknown event category '{event_category}'.")
    if severity not in EVENT_SEVERITIES:
        raise EventValidationError(f"Unknown event severity '{severity}'.")
    if not isinstance(safe_summary, str) or not safe_summary.strip():
        raise EventValidationError("safe_summary must be a non-empty string.")
    if len(safe_summary) > MAX_SAFE_SUMMARY_CHARS:
        raise EventValidationError(
            f"safe_summary exceeds {MAX_SAFE_SUMMARY_CHARS} characters."
        )
    if len(attributes) > MAX_EVENT_ATTRIBUTES:
        raise EventValidationError(
            f"Event attributes count ({len(attributes)}) exceeds {MAX_EVENT_ATTRIBUTES}."
        )

    cleaned: dict[str, Any] = {}
    for key, val in attributes.items():
        if not isinstance(key, str) or len(key) > MAX_ATTRIBUTE_KEY_CHARS:
            raise EventValidationError(f"Invalid attribute key '{key}'.")
        if key not in ALLOWED_ATTRIBUTE_KEYS:
            raise EventValidationError(f"Attribute key '{key}' is not in the safe allowlist.")
        if isinstance(val, str) and len(val) > MAX_STRING_ATTRIBUTE_CHARS:
            raise EventValidationError(
                f"String attribute '{key}' exceeds {MAX_STRING_ATTRIBUTE_CHARS} characters."
            )
        cleaned[key] = val

    serialized = json.dumps(cleaned, sort_keys=True)
    if len(serialized.encode("utf-8")) + len(safe_summary.encode("utf-8")) > MAX_SERIALIZED_EVENT_BYTES:
        raise EventValidationError(
            f"Serialized event exceeds {MAX_SERIALIZED_EVENT_BYTES} bytes."
        )
    return safe_summary.strip(), serialized
