"""
Bounded evidence-excerpt validation and evidence-table builder for Step 55.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.research_tools.models import (
    MAX_EXCERPT_CHARS,
    MAX_EXCERPTS_PER_SOURCE,
    SUPPORT_TYPES,
    ResearchEvidenceRecord,
    ResearchSourceRecord,
)


def validate_evidence_excerpt(
    *,
    excerpt: str,
    support_type: str,
    existing_chars_for_source: int,
) -> str:
    clean = excerpt.strip()
    if not clean:
        raise ValueError("Evidence excerpt cannot be empty.")
    if len(clean) > MAX_EXCERPT_CHARS:
        raise ValueError(f"Evidence excerpt exceeds maximum length of {MAX_EXCERPT_CHARS} characters.")
    if existing_chars_for_source + len(clean) > MAX_EXCERPTS_PER_SOURCE:
        raise ValueError(f"Source total excerpt limit ({MAX_EXCERPTS_PER_SOURCE} chars) exceeded.")
    if support_type not in SUPPORT_TYPES:
        raise ValueError(f"Invalid support_type '{support_type}'.")
    return clean


def build_evidence_table_rows(
    *,
    sources: list[ResearchSourceRecord],
    evidence_by_source: dict[str, list[ResearchEvidenceRecord]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for src in sources:
        for ev in evidence_by_source.get(src.source_id, []):
            rows.append({
                "claim": ev.claim_id,
                "source_id": src.source_id,
                "source_title": src.title or src.hostname,
                "display_url": src.display_url,
                "support_type": ev.support_type,
                "excerpt": ev.excerpt,
                "published_date": src.published_at or "unknown",
                "retrieved_date": src.retrieved_at,
                "confidence": ev.confidence,
                "notes": ev.safe_summary,
            })
    return rows
