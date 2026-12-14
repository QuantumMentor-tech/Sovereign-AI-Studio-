"""
Source comparison helper for Step 55.
Produces transparent evidence-based comparisons without hidden truth scores.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.research_tools.models import ResearchEvidenceRecord, ResearchSourceRecord


def compare_sources_data(
    *,
    topic: str,
    sources: list[ResearchSourceRecord],
    evidence_by_source: dict[str, list[ResearchEvidenceRecord]],
) -> dict[str, Any]:
    if len(sources) < 2:
        raise ValueError("At least two sources are required for comparison.")

    agreements: list[str] = []
    disagreements: list[str] = []
    date_differences: list[str] = []
    scope_differences: list[str] = []
    evidence_gaps: list[str] = []

    pub_dates = {s.source_id: (s.published_at or "unknown") for s in sources}
    if len(set(pub_dates.values())) > 1:
        date_differences.append(
            "Sources have differing publication dates: "
            + ", ".join(f"{sid}={dt}" for sid, dt in pub_dates.items())
        )

    claim_map: dict[str, dict[str, list[str]]] = {}
    for src in sources:
        evs = evidence_by_source.get(src.source_id, [])
        if not evs:
            evidence_gaps.append(f"Source '{src.title or src.hostname}' ({src.source_id}) has no recorded evidence excerpts.")
        for ev in evs:
            claim_map.setdefault(ev.claim_id, {}).setdefault(ev.support_type, []).append(src.source_id)

    for claim_id, support_buckets in claim_map.items():
        if "supports" in support_buckets and "contradicts" in support_buckets:
            disagreements.append(
                f"Claim '{claim_id}': supported by {support_buckets['supports']}, contradicted by {support_buckets['contradicts']}."
            )
        elif len(support_buckets.get("supports", [])) >= 2:
            agreements.append(
                f"Claim '{claim_id}': corroborated by {support_buckets['supports']}."
            )

    if len({s.hostname for s in sources}) > 1:
        scope_differences.append("Sources originate from multiple distinct domains.")

    confidence = "high" if agreements and not evidence_gaps else ("medium" if agreements or disagreements else "low")
    return {
        "topic": topic,
        "source_ids": [s.source_id for s in sources],
        "agreements": agreements,
        "disagreements": disagreements,
        "date_differences": date_differences,
        "scope_differences": scope_differences,
        "evidence_gaps": evidence_gaps,
        "confidence": confidence,
    }
