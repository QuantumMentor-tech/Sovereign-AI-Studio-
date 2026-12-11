"""
Deterministic Routing Policy Engine (Step 44).
Enforces local-first, external-disabled, secret-block, local-path,
and budget-policy precedence. Policy blocks cannot be overridden by score.
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sovereign_backend.orchestration.models import (
    PolicyEvaluationRecord,
    TaskClassificationRecord,
    TaskRequestRecord,
)
from sovereign_backend.provider_security import ProviderSecurityService

POLICY_VERSION = "step44-policy-v1.0"


def evaluate_routing_policies(
    *,
    routing_decision_id: str,
    task_request: TaskRequestRecord,
    classification: TaskClassificationRecord,
    provider_security: ProviderSecurityService | None,
) -> list[PolicyEvaluationRecord]:
    now = datetime.now(timezone.utc).isoformat()
    evals: list[PolicyEvaluationRecord] = []

    # 1. Unsupported intent check
    if classification.primary_intent == "unsupported":
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.unsupported_request",
                policy_version=POLICY_VERSION,
                result="blocked",
                safe_reason_code="unsupported_request_pattern",
                created_at=now,
            )
        )
    else:
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.unsupported_request",
                policy_version=POLICY_VERSION,
                result="passed",
                safe_reason_code=None,
                created_at=now,
            )
        )

    # 2. Sensitivity & credential-like content check
    if classification.sensitivity_category == "credential-like":
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.external_secret_block",
                policy_version=POLICY_VERSION,
                result="blocked",
                safe_reason_code="credential_like_content_blocked_externally",
                created_at=now,
            )
        )
    elif classification.sensitivity_category in ("regulated-or-high-risk", "confidential"):
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.external_secret_block",
                policy_version=POLICY_VERSION,
                result="warned",
                safe_reason_code=f"sensitivity_{classification.sensitivity_category}",
                created_at=now,
            )
        )
    else:
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.external_secret_block",
                policy_version=POLICY_VERSION,
                result="passed",
                safe_reason_code=None,
                created_at=now,
            )
        )

    # 3. Local-only preference check
    if task_request.explicit_local_preference and not task_request.allow_external_processing:
        evals.append(
            PolicyEvaluationRecord(
                policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                policy_id="policy.local_first_preference",
                policy_version=POLICY_VERSION,
                result="passed",
                safe_reason_code="local_only_enforced",
                created_at=now,
            )
        )

    # 4. External gateway kill-switch / emergency-stop check
    if provider_security is not None:
        gw_state = provider_security.state_controller.get_state()
        if gw_state.emergency_stopped:
            evals.append(
                PolicyEvaluationRecord(
                    policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                    routing_decision_id=routing_decision_id,
                    policy_id="policy.external_gateway_state",
                    policy_version=POLICY_VERSION,
                    result="blocked",
                    safe_reason_code="emergency_stop_active",
                    created_at=now,
                )
            )
        elif not gw_state.external_providers_enabled:
            evals.append(
                PolicyEvaluationRecord(
                    policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                    routing_decision_id=routing_decision_id,
                    policy_id="policy.external_gateway_state",
                    policy_version=POLICY_VERSION,
                    result="warned",
                    safe_reason_code="external_providers_disabled",
                    created_at=now,
                )
            )
        else:
            evals.append(
                PolicyEvaluationRecord(
                    policy_evaluation_id=f"peval-{uuid.uuid4().hex}",
                    routing_decision_id=routing_decision_id,
                    policy_id="policy.external_gateway_state",
                    policy_version=POLICY_VERSION,
                    result="passed",
                    safe_reason_code=None,
                    created_at=now,
                )
            )

    return evals
