"""
Outbound payload preview & minimization (Step 43).
Inspects system instruction + messages for secrets and local paths,
estimates input tokens and cost, and never returns raw secret values.
"""
from __future__ import annotations

from typing import Iterable, Sequence

from sovereign_backend.provider_security.budgets import BudgetPolicyEngine
from sovereign_backend.provider_security.models import OutboundPayloadPreview
from sovereign_backend.provider_security.path_scanner import (
    redact_local_paths,
    scan_texts_for_local_paths,
)
from sovereign_backend.provider_security.pricing import PricingService
from sovereign_backend.provider_security.secret_scanner import scan_texts_for_secrets


def estimate_tokens_heuristic(text: str) -> int:
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def build_outbound_preview(
    *,
    provider_id: str,
    provider_model_id: str,
    system_instruction: str | None,
    messages: Sequence[dict[str, str]],
    max_output_tokens: int,
    pricing_service: PricingService,
    budget_engine: BudgetPolicyEngine,
    active_secrets: Iterable[str] = (),
    consent_granted: bool = False,
    requires_consent: bool = True,
) -> OutboundPayloadPreview:
    segments: list[tuple[str, str]] = []
    if system_instruction:
        segments.append(("system_instruction", system_instruction))
    for idx, msg in enumerate(messages):
        content = msg.get("content", "")
        if content:
            segments.append((f"message[{idx}]", content))

    secret_findings = scan_texts_for_secrets(segments, active_secrets=active_secrets)
    path_findings = scan_texts_for_local_paths(segments)

    total_chars = sum(len(text) for _, text in segments)
    estimated_input_tokens = max(1, (total_chars + 3) // 4) if total_chars > 0 else 0

    est_cost, currency, _profile_id, confidence = pricing_service.estimate_cost(
        provider_id=provider_id,
        provider_model_id=provider_model_id,
        input_tokens=estimated_input_tokens,
        output_tokens=max_output_tokens,
        provider_reported=False,
    )

    budget_eval = budget_engine.evaluate_request(
        provider_id=provider_id,
        provider_model_id=provider_model_id,
        estimated_cost_minor_units=est_cost,
        cost_confidence=confidence,
        unknown_cost_confirmed=False,
    )

    blocked_reasons: list[str] = []
    warnings: list[str] = list(budget_eval.warnings)

    if secret_findings:
        blocked_reasons.append(
            f"Detected {len(secret_findings)} potential secret(s) in outbound payload."
        )
    if path_findings:
        warnings.append(
            f"Detected {len(path_findings)} local filesystem path(s); redact before sending."
        )
    blocked_reasons.extend(budget_eval.blocked_reasons)

    return OutboundPayloadPreview(
        provider_id=provider_id,
        provider_model_id=provider_model_id,
        system_instruction_included=bool(system_instruction),
        message_count=len(messages),
        estimated_input_tokens=estimated_input_tokens,
        max_output_tokens=max_output_tokens,
        estimated_cost_minor_units=est_cost,
        currency=currency,
        cost_confidence=confidence,
        secret_findings=secret_findings,
        path_findings=path_findings,
        blocked_reasons=blocked_reasons,
        warnings=warnings,
        requires_consent=requires_consent,
        consent_granted=consent_granted,
    )


def sanitize_outbound_messages(
    messages: Sequence[dict[str, str]],
    *,
    redact_paths: bool = True,
) -> list[dict[str, str]]:
    if not redact_paths:
        return [dict(m) for m in messages]
    sanitized: list[dict[str, str]] = []
    for msg in messages:
        copy = dict(msg)
        if "content" in copy and isinstance(copy["content"], str):
            copy["content"] = redact_local_paths(copy["content"])
        sanitized.append(copy)
    return sanitized
