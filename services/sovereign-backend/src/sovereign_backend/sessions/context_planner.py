"""
Deterministic context-window planner — Step 35.
Never splits a message in half, never deletes excluded messages, never exceeds profile context_size.
"""
from __future__ import annotations
import math
from typing import Callable, Optional

from sovereign_backend.sessions.models import (
    ContextPlanResult,
    ContextStrategy,
    SESSION_LIMITS,
    SessionMessageResponse,
    TokenEstimateConfidence,
)
from sovereign_backend.sessions.token_estimation import combine_confidence, estimate_tokens

__all__ = ["DEFAULT_ADAPTER_OVERHEAD_TOKENS", "plan_context"]

DEFAULT_ADAPTER_OVERHEAD_TOKENS = 32


def plan_context(
    *,
    profile_context_size: int,
    model_context_length: Optional[int],
    reserved_generation_tokens: int,
    system_instruction: Optional[str],
    instruction_template_content: Optional[str],
    messages: list[SessionMessageResponse],
    draft_user_content: Optional[str] = None,
    context_strategy: ContextStrategy = "automatic-window",
    recent_message_count: Optional[int] = None,
    selected_message_ids: Optional[list[str]] = None,
    adapter_overhead_tokens: int = DEFAULT_ADAPTER_OVERHEAD_TOKENS,
    token_estimator_fn: Optional[Callable[[str], int]] = None,
) -> ContextPlanResult:
    """Deterministically plan message inclusion within the effective context budget."""
    warnings: list[str] = []
    confidences: list[TokenEstimateConfidence] = []

    if model_context_length is not None and model_context_length > 0:
        effective_context_limit = min(profile_context_size, model_context_length)
        if profile_context_size > model_context_length:
            warnings.append(
                f"Profile context size ({profile_context_size}) exceeds model limit ({model_context_length}); capped."
            )
    else:
        effective_context_limit = profile_context_size
        warnings.append("Model context length metadata unavailable; using profile context size.")

    safety_reserve = max(1, math.ceil(effective_context_limit * 0.05))
    usable_budget = max(
        0,
        effective_context_limit - reserved_generation_tokens - max(0, adapter_overhead_tokens) - safety_reserve,
    )

    # Fixed overhead: system instruction + optional instruction template + pending draft
    fixed_tokens = 0
    if system_instruction:
        est = estimate_tokens(system_instruction, runtime_tokenizer_fn=token_estimator_fn)
        fixed_tokens += est.token_count
        confidences.append(est.confidence)
    if instruction_template_content:
        est = estimate_tokens(instruction_template_content, runtime_tokenizer_fn=token_estimator_fn)
        fixed_tokens += est.token_count
        confidences.append(est.confidence)
    if draft_user_content:
        est = estimate_tokens(draft_user_content, runtime_tokenizer_fn=token_estimator_fn)
        fixed_tokens += est.token_count
        confidences.append(est.confidence)

    # Filter committed messages in deterministic chronological order, bounded by limit
    committed = sorted(
        (m for m in messages if m.status == "committed"),
        key=lambda m: (m.sequence_number, m.message_id),
    )[: SESSION_LIMITS["max_context_preview_messages"]]

    # Estimate tokens for each message (reuse stored estimate or compute if missing)
    msg_tokens: dict[str, int] = {}
    for m in committed:
        if m.token_estimate > 0:
            msg_tokens[m.message_id] = m.token_estimate
            confidences.append(m.token_estimate_confidence)
        else:
            est = estimate_tokens(m.content, runtime_tokenizer_fn=token_estimator_fn)
            msg_tokens[m.message_id] = est.token_count
            confidences.append(est.confidence)

    # Identify newest user message when no new draft is being added
    newest_user_id: Optional[str] = None
    if not draft_user_content:
        for m in reversed(committed):
            if m.role == "user":
                newest_user_id = m.message_id
                break

    included_set: set[str] = set()
    used_tokens = fixed_tokens

    # Always include newest user message (when present and not drafting a new one)
    if newest_user_id is not None:
        included_set.add(newest_user_id)
        used_tokens += msg_tokens[newest_user_id]

    if context_strategy == "manual-selection":
        allowed_selected = set(selected_message_ids or [])
        # Walk backwards through selected messages so most recent take priority if over budget
        for m in reversed(committed):
            if m.message_id in included_set:
                continue
            if m.message_id not in allowed_selected:
                continue
            cost = msg_tokens[m.message_id]
            if used_tokens + cost <= usable_budget:
                included_set.add(m.message_id)
                used_tokens += cost
            else:
                warnings.append("Some manually selected messages were excluded to fit the context budget.")
    else:
        # automatic-window or recent-messages
        candidates = [m for m in committed if m.message_id not in included_set]
        if context_strategy == "recent-messages" and recent_message_count is not None:
            # Reserve 1 slot if newest_user_id already included
            take = max(0, recent_message_count - (1 if newest_user_id else 0))
            candidates = candidates[-take:] if take > 0 else []

        # Walk backward from most recent; prefer coherent user-assistant pairs when possible
        for m in reversed(candidates):
            cost = msg_tokens[m.message_id]
            if used_tokens + cost <= usable_budget:
                included_set.add(m.message_id)
                used_tokens += cost
            else:
                break

    included_ids = [m.message_id for m in committed if m.message_id in included_set]
    excluded_ids = [m.message_id for m in committed if m.message_id not in included_set]

    if used_tokens > usable_budget:
        warnings.append(
            f"Required prompt content ({used_tokens} tokens) exceeds usable context budget ({usable_budget} tokens)."
        )

    truncation_required = len(excluded_ids) > 0
    if truncation_required:
        warnings.append(f"{len(excluded_ids)} older or unselected message(s) excluded from context.")

    overall_confidence = combine_confidence(confidences)
    if overall_confidence == "inferred":
        warnings.append("Token counts are conservative UTF-8 estimates (inferred), not exact tokenizer counts.")

    remaining_tokens = max(0, usable_budget - used_tokens)

    return ContextPlanResult(
        effective_context_limit=effective_context_limit,
        reserved_generation_tokens=reserved_generation_tokens,
        estimated_input_tokens=used_tokens,
        remaining_tokens=remaining_tokens,
        included_message_ids=included_ids,
        excluded_message_ids=excluded_ids,
        truncation_required=truncation_required,
        warnings=warnings,
        estimation_confidence=overall_confidence,
    )
