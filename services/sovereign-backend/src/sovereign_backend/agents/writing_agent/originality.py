"""
Originality overlap heuristic for Step 66 (editorial signal, not legal certification).
"""
from __future__ import annotations

from sovereign_backend.agents.writing_agent.models import (
    OriginalityState,
    SourceBindingInput,
)


def assess_originality(
    content: str,
    sources: list[SourceBindingInput],
) -> OriginalityState:
    draft_words = set(content.lower().split())
    if not draft_words:
        return OriginalityState.UNKNOWN
    max_overlap = 0.0
    for s in sources:
        if not s.excerpt_text:
            continue
        src_words = set(s.excerpt_text.lower().split())
        if not src_words:
            continue
        overlap = len(draft_words & src_words) / max(1, len(draft_words))
        max_overlap = max(max_overlap, overlap)

    if max_overlap >= 0.75:
        return OriginalityState.HIGH_OVERLAP
    if max_overlap >= 0.40:
        return OriginalityState.MODERATE_OVERLAP
    return OriginalityState.LOW_OVERLAP
