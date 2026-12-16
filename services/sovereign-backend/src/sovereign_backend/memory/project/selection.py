"""
Project-scoped context selection and token budgeting for Step 60.
Enforces 20% project budget and 30% combined project + user memory cap.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.project.models import (
    DEFAULT_PROJECT_BUDGET_RATIO,
    HARD_MAX_COMBINED_BUDGET_RATIO,
    estimate_tokens,
)

_PRIORITY_CAT_BOOST = {
    "security-rule": 30,
    "privacy-rule": 30,
    "do-not-change-rule": 25,
    "architecture-decision": 20,
    "technology-choice": 15,
    "coding-convention": 12,
    "ui-ux-rule": 10,
}


def select_project_memories(
    items: list[dict[str, Any]],
    *,
    settings: dict[str, Any],
    open_conflict_item_ids: set[str],
    context_window_tokens: int,
    workspace_id: str | None = None,
    repository_id: str | None = None,
    archived_workspace_ids: set[str] | None = None,
    task_categories: set[str] | None = None,
    include_manual_ids: set[str] | None = None,
    user_memory_tokens_used: int = 0,
) -> dict[str, Any]:
    manual_ids = include_manual_ids or set()
    archived_ws = archived_workspace_ids or set()
    proj_cap = int(context_window_tokens * min(float(settings.get("project_budget_ratio", DEFAULT_PROJECT_BUDGET_RATIO)), DEFAULT_PROJECT_BUDGET_RATIO))
    comb_cap = int(context_window_tokens * min(float(settings.get("combined_budget_ratio", HARD_MAX_COMBINED_BUDGET_RATIO)), HARD_MAX_COMBINED_BUDGET_RATIO))
    remaining_combined = max(0, comb_cap - max(0, user_memory_tokens_used))
    budget_tokens = min(proj_cap, remaining_combined)

    enabled = bool(settings.get("enabled", True)) and not bool(settings.get("archived", False))
    auto_use = bool(settings.get("automatic_context_use", True))

    eligible: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []

    for item in items:
        pid = item["project_memory_id"]
        if item.get("status") != "active":
            excluded.append({"project_memory_id": pid, "reason": f"status_{item.get('status')}", "token_estimate": 0})
            continue
        if item.get("staleness_state") == "invalid-reference":
            excluded.append({"project_memory_id": pid, "reason": "invalid_reference", "token_estimate": 0})
            continue
        if pid in open_conflict_item_ids:
            excluded.append({"project_memory_id": pid, "reason": "open_conflict", "token_estimate": 0})
            continue
        if not enabled:
            excluded.append({"project_memory_id": pid, "reason": "project_memory_disabled_or_archived", "token_estimate": 0})
            continue

        scope_type = item.get("scope_type", "project")
        item_ws = item.get("workspace_id")
        item_repo = item.get("repository_id")
        if item_ws and item_ws in archived_ws:
            excluded.append({"project_memory_id": pid, "reason": "workspace_archived", "token_estimate": 0})
            continue
        if scope_type == "workspace" and item_ws != workspace_id:
            excluded.append({"project_memory_id": pid, "reason": "workspace_scope_mismatch", "token_estimate": 0})
            continue
        if scope_type == "repository" and (item_ws != workspace_id or item_repo != repository_id):
            excluded.append({"project_memory_id": pid, "reason": "repository_scope_mismatch", "token_estimate": 0})
            continue

        elig = item.get("context_eligibility", "task-matched")
        is_manual = pid in manual_ids
        if elig == "never":
            excluded.append({"project_memory_id": pid, "reason": "never_eligible", "token_estimate": 0})
            continue
        if elig == "manual-only" and not is_manual:
            excluded.append({"project_memory_id": pid, "reason": "manual_only", "token_estimate": 0})
            continue
        if elig == "task-matched" and not is_manual and task_categories and item["category"] not in task_categories:
            excluded.append({"project_memory_id": pid, "reason": "task_not_matched", "token_estimate": 0})
            continue
        if elig == "automatic" and not auto_use and not is_manual:
            excluded.append({"project_memory_id": pid, "reason": "automatic_context_disabled", "token_estimate": 0})
            continue

        eligible.append(item)

    eligible.sort(
        key=lambda r: (
            1 if r["project_memory_id"] in manual_ids else 0,
            _PRIORITY_CAT_BOOST.get(r["category"], 0) + int(r.get("priority", 3)) * 5,
            r.get("updated_at", ""),
        ),
        reverse=True,
    )

    selected: list[dict[str, Any]] = []
    tokens_used = 0
    for item in eligible:
        tok = estimate_tokens(f"[{item['category']}] {item['title']}: {item['safe_summary']}")
        if tokens_used + tok <= budget_tokens:
            tokens_used += tok
            selected.append({
                **item,
                "token_estimate": tok,
                "selection_reason": "manual-selected" if item["project_memory_id"] in manual_ids else f"scope:{item['scope_type']}-eligibility:{item['context_eligibility']}",
            })
        else:
            excluded.append({"project_memory_id": item["project_memory_id"], "reason": "budget_exceeded", "token_estimate": tok})

    return {
        "budget_tokens": budget_tokens,
        "combined_cap_tokens": comb_cap,
        "tokens_used": tokens_used,
        "selected": selected,
        "excluded": excluded,
    }
