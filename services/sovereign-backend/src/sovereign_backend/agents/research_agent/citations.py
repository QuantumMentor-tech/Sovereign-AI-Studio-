"""
Citation validation for Step 68 (accepted sources only).
"""
from __future__ import annotations

from typing import Any


def build_validated_citations(
    accepted_sources: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    return [
        {
            "citation_label": f"[S{idx + 1}]",
            "research_source_id": s["research_source_id"],
            "source_revision": s.get("source_revision", "rev-1"),
            "title": s["title"],
            "freshness_state": s.get("freshness_state", "stable"),
        }
        for idx, s in enumerate(accepted_sources)
        if s.get("status") == "accepted"
    ]
