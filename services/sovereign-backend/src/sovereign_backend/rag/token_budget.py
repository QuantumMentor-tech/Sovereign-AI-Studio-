"""
Context budgeting for Step 63 (evidence allocation 30-50% recommended, 60% hard max).
"""
from __future__ import annotations

from sovereign_backend.rag.models import DEFAULT_EVIDENCE_BUDGET_RATIO, HARD_MAX_EVIDENCE_BUDGET_RATIO


def compute_rag_budgets(
    *,
    context_window_tokens: int,
    evidence_budget_ratio: float = DEFAULT_EVIDENCE_BUDGET_RATIO,
) -> dict[str, int]:
    ratio = min(max(0.10, float(evidence_budget_ratio)), HARD_MAX_EVIDENCE_BUDGET_RATIO)
    ev_tokens = int(context_window_tokens * ratio)
    mem_tokens = int(context_window_tokens * 0.20)
    sys_tokens = int(context_window_tokens * 0.10)
    req_tokens = int(context_window_tokens * 0.10)
    out_tokens = max(128, context_window_tokens - ev_tokens - mem_tokens - sys_tokens - req_tokens)
    return {
        "context_window_tokens": context_window_tokens,
        "system_policy_tokens": sys_tokens,
        "memory_tokens": mem_tokens,
        "evidence_tokens": ev_tokens,
        "current_request_tokens": req_tokens,
        "reserved_output_tokens": out_tokens,
    }
