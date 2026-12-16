"""
Evidence filtering (stale, removed, blocklisted, credential-like, and injection-blocked) for Step 63.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.sensitivity import scan_memory_text
from sovereign_backend.rag.injection_defense import classify_injection_risk


def filter_retrieved_candidates(
    candidates: list[dict[str, Any]],
    *,
    blocked_source_ids: set[str],
    require_current_only: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    accepted: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []

    for cand in candidates:
        sid = cand["source_id"]
        if sid in blocked_source_ids:
            excluded.append({**cand, "injection_state": "none", "exclusion_reason": "source_blocklisted"})
            continue
        if require_current_only and cand.get("staleness_state") != "current":
            excluded.append({**cand, "injection_state": "none", "exclusion_reason": "stale_source_excluded"})
            continue
        snippet = cand.get("safe_snippet") or ""
        _, sens_reasons = scan_memory_text(snippet)
        if "credential_like_content_blocked" in sens_reasons:
            excluded.append({**cand, "injection_state": "none", "exclusion_reason": "credential_like_content_blocked"})
            continue
        inj_state, _ = classify_injection_risk(snippet)
        if inj_state == "blocked":
            excluded.append({**cand, "injection_state": "blocked", "exclusion_reason": "prompt_injection_blocked"})
            continue
        accepted.append({**cand, "injection_state": inj_state})

    return accepted, excluded
