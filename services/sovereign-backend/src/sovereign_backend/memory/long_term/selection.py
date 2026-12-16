"""
Cross-session context selection and token-budget planning for Step 59.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sovereign_backend.memory.long_term.models import (
    DEFAULT_BUDGET_RATIO,
    HARD_MAX_BUDGET_RATIO,
    estimate_tokens,
)

_CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}


def _is_expired(expires_at: str | None, now: datetime) -> bool:
    if not expires_at:
        return False
    parsed = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed <= now


def _scope_matches(
    item: dict[str, Any],
    *,
    domain: str | None,
    agent_id: str | None,
    tool_category: str | None,
) -> bool:
    scope = item.get("scope", "global")
    target = (item.get("scope_target") or "").strip().lower()
    if scope == "global":
        return True
    if scope == "domain":
        return bool(domain and domain.strip().lower() == target)
    if scope == "agent":
        return bool(agent_id and agent_id.strip().lower() == target)
    if scope == "tool-category":
        return bool(tool_category and tool_category.strip().lower() == target)
    return False


def select_long_term_memories(
    items: list[dict[str, Any]],
    *,
    settings: dict[str, Any],
    open_conflict_item_ids: set[str],
    context_window_tokens: int,
    budget_ratio: float | None = None,
    domain: str | None = None,
    agent_id: str | None = None,
    tool_category: str | None = None,
    include_manual_ids: set[str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """
    Deterministically selects active, non-expired, non-conflicting long-term memories
    within the configured token budget (default 15%, hard max 25%).
    """
    current_time = now or datetime.now(timezone.utc)
    manual_ids = include_manual_ids or set()
    requested_ratio = budget_ratio if budget_ratio is not None else float(
        settings.get("default_budget_ratio", DEFAULT_BUDGET_RATIO)
    )
    effective_ratio = min(max(0.0, requested_ratio), HARD_MAX_BUDGET_RATIO)
    budget_tokens = max(0, int(context_window_tokens * effective_ratio))

    enabled = bool(settings.get("enabled", True))
    auto_enabled = bool(settings.get("automatic_context_use", False))

    eligible: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []

    for item in items:
        item_id = item["long_term_memory_id"]
        status = item.get("status", "active")
        if status != "active":
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": f"status_{status}",
                "estimated_tokens": 0,
            })
            continue
        if _is_expired(item.get("expires_at"), current_time):
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "expired",
                "estimated_tokens": 0,
            })
            continue
        if item_id in open_conflict_item_ids:
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "open_conflict",
                "estimated_tokens": 0,
            })
            continue

        eligibility = item.get("context_eligibility", "automatic")
        sensitivity = item.get("sensitivity_category", "internal")
        if not enabled:
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "long_term_memory_disabled",
                "estimated_tokens": 0,
            })
            continue
        if eligibility == "never" or sensitivity == "restricted":
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "never_eligible",
                "estimated_tokens": 0,
            })
            continue

        is_manually_requested = item_id in manual_ids
        if eligibility == "manual-only" and not is_manually_requested:
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "manual_only",
                "estimated_tokens": 0,
            })
            continue
        if eligibility == "automatic" and not auto_enabled and not is_manually_requested:
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "automatic_context_disabled",
                "estimated_tokens": 0,
            })
            continue

        if not _scope_matches(item, domain=domain, agent_id=agent_id, tool_category=tool_category):
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "scope_mismatch",
                "estimated_tokens": 0,
            })
            continue

        eligible.append(item)

    eligible.sort(
        key=lambda r: (
            1 if r["long_term_memory_id"] in manual_ids else 0,
            int(r.get("priority", 3)),
            _CONFIDENCE_RANK.get(r.get("confidence", "medium"), 2),
            r.get("updated_at", ""),
        ),
        reverse=True,
    )

    selected: list[dict[str, Any]] = []
    tokens_used = 0
    for item in eligible:
        item_id = item["long_term_memory_id"]
        rendered = f"[{item['category']}] {item['title']}: {item['statement']}"
        tok = estimate_tokens(rendered)
        if tokens_used + tok <= budget_tokens:
            tokens_used += tok
            selected.append({
                **item,
                "estimated_tokens": tok,
                "selection_reason": "manual-selected" if item_id in manual_ids else "automatic-priority-scope",
            })
        else:
            excluded.append({
                "long_term_memory_id": item_id,
                "reason": "budget_exceeded",
                "estimated_tokens": tok,
            })

    return {
        "budget_tokens": budget_tokens,
        "budget_ratio": effective_ratio,
        "tokens_used": tokens_used,
        "selected": selected,
        "excluded": excluded,
    }
