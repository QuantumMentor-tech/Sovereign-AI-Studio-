"""
Privacy-fit evaluator (Step 47).
"""
from __future__ import annotations

from sovereign_backend.selection.models import PrivacyFitState


def evaluate_privacy_fit(
    *,
    is_local: bool,
    sensitivity_category: str,
    local_only: bool,
    external_allowed: bool,
) -> tuple[PrivacyFitState, str | None]:
    if is_local:
        return "local", None
    if local_only or not external_allowed:
        return "external-blocked", "Local-only policy blocks external targets."
    if sensitivity_category == "credential-like":
        return "external-blocked", "Credential-like content blocks external routing."
    if sensitivity_category in ("confidential", "regulated-or-high-risk", "unknown"):
        return "external-review-required", f"Sensitivity '{sensitivity_category}' requires Step 48 review."
    return "external-approved", None
