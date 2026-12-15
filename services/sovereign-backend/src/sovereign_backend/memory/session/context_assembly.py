"""
Bounded, prioritized, session-only context assembly and token budgeting for Step 58.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sovereign_backend.memory.models import MAX_MEMORY_BUDGET_RATIO

_TYPE_PRIORITY = {
    "constraint": 1,
    "decision": 2,
    "unresolved-question": 3,
    "action-item": 4,
    "execution-outcome": 5,
    "goal": 6,
    "artifact-reference": 7,
    "source-reference": 7,
}


def estimate_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4) if text else 0


def assemble_session_context(
    *,
    session_id: str,
    system_instructions: str,
    task_context: str,
    memory_items: list[dict[str, Any]],
    latest_summary: dict[str, Any] | None,
    recent_messages: list[dict[str, Any]],
    current_user_message: str,
    max_input_tokens: int = 4096,
    reserved_output_tokens: int = 512,
    conflicting_item_ids: set[str] | None = None,
) -> dict[str, Any]:
    available_input = max(256, max_input_tokens - reserved_output_tokens)
    memory_budget = max(64, int(available_input * MAX_MEMORY_BUDGET_RATIO))
    now_iso = datetime.now(timezone.utc).isoformat()
    conflicts = conflicting_item_ids or set()

    selected_items: list[dict[str, Any]] = []
    excluded_reasons: list[dict[str, str]] = []
    used_memory_tokens = 0

    eligible: list[dict[str, Any]] = []
    for item in memory_items:
        iid = item["memory_item_id"]
        if item.get("session_id") != session_id:
            excluded_reasons.append({"memory_item_id": iid, "reason": "cross_session_blocked"})
            continue
        if item.get("status") != "approved":
            excluded_reasons.append({"memory_item_id": iid, "reason": f"status_{item.get('status')}"})
            continue
        if item.get("verification_state") == "contradicted" or iid in conflicts:
            excluded_reasons.append({"memory_item_id": iid, "reason": "contradicted_or_conflicted"})
            continue
        if item.get("expires_at") and str(item["expires_at"]) <= now_iso:
            excluded_reasons.append({"memory_item_id": iid, "reason": "expired"})
            continue
        eligible.append(item)

    eligible.sort(
        key=lambda x: (
            _TYPE_PRIORITY.get(x.get("memory_type", ""), 9),
            0 if x.get("verification_state") in {"user-verified", "user-stated", "execution-verified"} else 1,
        )
    )

    for item in eligible:
        toks = estimate_tokens(item["safe_summary"])
        if used_memory_tokens + toks > memory_budget:
            excluded_reasons.append({"memory_item_id": item["memory_item_id"], "reason": "memory_budget_exceeded"})
            continue
        selected_items.append(item)
        used_memory_tokens += toks

    summary_text = ""
    summary_tokens = 0
    if latest_summary and not latest_summary.get("superseded"):
        summary_text = latest_summary.get("summary_text", "")
        summary_tokens = estimate_tokens(summary_text)

    sys_tokens = estimate_tokens(system_instructions)
    task_tokens = estimate_tokens(task_context)
    cur_tokens = estimate_tokens(current_user_message)
    remaining_for_recent = max(0, available_input - sys_tokens - task_tokens - used_memory_tokens - summary_tokens - cur_tokens)

    selected_recent: list[dict[str, Any]] = []
    recent_tokens = 0
    for msg in reversed(recent_messages):
        mtok = estimate_tokens(str(msg.get("content", "")))
        if recent_tokens + mtok > remaining_for_recent:
            break
        selected_recent.append(msg)
        recent_tokens += mtok
    selected_recent.reverse()

    total_estimated = sys_tokens + task_tokens + used_memory_tokens + summary_tokens + recent_tokens + cur_tokens
    return {
        "session_id": session_id,
        "system_instruction_tokens": sys_tokens,
        "task_context_tokens": task_tokens,
        "memory_tokens": used_memory_tokens,
        "memory_budget_tokens": memory_budget,
        "summary_tokens": summary_tokens,
        "recent_history_tokens": recent_tokens,
        "current_message_tokens": cur_tokens,
        "reserved_output_tokens": reserved_output_tokens,
        "total_estimated_tokens": total_estimated,
        "selected_memory_items": selected_items,
        "selected_summary_id": latest_summary["summary_id"] if (latest_summary and summary_text) else None,
        "selected_recent_count": len(selected_recent),
        "excluded_reasons": excluded_reasons,
        "truncated": len(selected_recent) < len(recent_messages),
    }
