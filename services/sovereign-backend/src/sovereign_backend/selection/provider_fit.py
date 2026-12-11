"""
External provider-fit evaluator (Step 47).
Never activates credentials to evaluate fit.
"""
from __future__ import annotations

from sovereign_backend.selection.models import ProviderFitState


def evaluate_provider_fit(
    *,
    global_enabled: bool,
    emergency_stopped: bool,
    provider_enabled: bool,
    availability_state: str,
    credential_valid: bool,
) -> tuple[ProviderFitState, list[str]]:
    reasons: list[str] = []
    if emergency_stopped:
        reasons.append("emergency_stop_active")
        return "blocked", reasons
    if not global_enabled:
        reasons.append("external_providers_globally_disabled")
        return "blocked", reasons
    if not provider_enabled:
        reasons.append("provider_disabled")
        return "blocked", reasons
    if not credential_valid:
        reasons.append("credential_missing_or_invalid")
        return "blocked", reasons
    if availability_state in ("unavailable", "offline"):
        reasons.append("provider_unavailable")
        return "temporarily-unavailable", reasons
    if availability_state == "degraded":
        return "ready-with-warning", ["provider_degraded"]
    return "ready", []
