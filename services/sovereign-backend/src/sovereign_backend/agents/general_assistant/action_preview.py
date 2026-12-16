"""
Sanitized action-preview formatter for Step 64 tool proposals.
"""
from __future__ import annotations

from typing import Any


def build_action_preview(
    *,
    tool_id: str,
    action_type: str,
    scope_summary: str,
    parameters_redacted: dict[str, Any],
    risk_level: str,
    reversible: bool,
) -> str:
    rev_label = "reversible" if reversible else "irreversible"
    return (
        f"Tool '{tool_id}' ({action_type}) | Scope: {scope_summary} | "
        f"Risk: {risk_level} | {rev_label} | Params: {len(parameters_redacted)} field(s)"
    )
