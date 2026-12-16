"""
Per-run stable citation identifier assignment (S1, S2, S3...) for Step 63.
"""
from __future__ import annotations

import uuid
from typing import Any

from sovereign_backend.rag.models import utc_now_iso


def assign_run_citations(
    *,
    rag_run_id: str,
    evidence_blocks: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    citations: list[dict[str, Any]] = []
    idx = 1
    now = utc_now_iso()
    for ev in evidence_blocks:
        if not ev.get("included", True):
            continue
        citations.append({
            "citation_id": f"cit_{uuid.uuid4().hex[:14]}",
            "rag_run_id": rag_run_id,
            "citation_label": f"S{idx}",
            "source_id": ev["source_id"],
            "source_revision_id": ev["source_revision_id"],
            "retrieval_chunk_id": ev["retrieval_chunk_id"],
            "source_title": ev["source_title"],
            "source_locator": ev.get("source_locator") or {},
            "evidence_block_id": ev["evidence_block_id"],
            "excerpt_digest": ev["content_digest"],
            "freshness_state": ev.get("freshness_state", "current"),
            "created_at": now,
        })
        idx += 1
    return citations
