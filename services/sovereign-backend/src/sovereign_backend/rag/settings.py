"""
RAG settings normalization for Step 63.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.rag.models import (
    DEFAULT_EVIDENCE_BUDGET_RATIO,
    DEFAULT_RAG_MODE,
    HARD_MAX_EVIDENCE_BUDGET_RATIO,
    RAG_MODES,
)


def normalize_rag_settings(raw: dict[str, Any]) -> dict[str, Any]:
    mode = str(raw.get("default_rag_mode", DEFAULT_RAG_MODE)).strip().lower()
    if mode not in RAG_MODES:
        mode = DEFAULT_RAG_MODE
    ev_ratio = float(raw.get("max_evidence_budget_ratio", DEFAULT_EVIDENCE_BUDGET_RATIO))
    ev_ratio = min(max(0.05, ev_ratio), HARD_MAX_EVIDENCE_BUDGET_RATIO)
    return {
        "settings_id": raw.get("settings_id", "default"),
        "default_rag_mode": mode,
        "allow_query_rewriting": bool(raw.get("allow_query_rewriting", False)),
        "allow_external_transfer": bool(raw.get("allow_external_transfer", False)),
        "max_evidence_budget_ratio": ev_ratio,
        "hard_evidence_budget_ratio": HARD_MAX_EVIDENCE_BUDGET_RATIO,
        "revision": int(raw.get("revision", 1)),
        "updated_at": raw["updated_at"],
    }
