"""
Approval gate condition & scope validation (Step 48).
"""
from __future__ import annotations

from sovereign_backend.authorization.models import ApprovalGateKind, ApprovalScope

APPROVED_MACHINE_CONDITIONS: frozenset[str] = frozenset(
    {
        "max_input_tokens",
        "max_output_tokens",
        "max_cost_minor_units",
        "selected_provider_id",
        "selected_profile_id",
        "no_fallback",
        "local_only_fallback",
        "no_persistent_write",
        "require_output_review",
    }
)

NO_BLANKET_GATES: frozenset[ApprovalGateKind] = frozenset(
    {
        "external-data-transfer",
        "destructive-action",
        "credential-change",
        "security-setting-change",
        "external-cost",
        "send-communication",
        "publish-content",
    }
)


def validate_approval_conditions(raw: dict[str, object]) -> dict[str, object]:
    for key in raw:
        if key not in APPROVED_MACHINE_CONDITIONS:
            raise ValueError(f"Unsupported machine-enforceable condition: '{key}'.")
    return dict(raw)


def validate_approval_scope(gate_kind: ApprovalGateKind, scope: ApprovalScope) -> None:
    if scope not in ("one-action", "one-plan-step", "one-execution-run", "one-session-request"):
        raise ValueError(f"Unsupported approval_scope: '{scope}'.")
    # Blanket permanent scopes don't exist in the enum; all 4 are bounded single-scope grants.
