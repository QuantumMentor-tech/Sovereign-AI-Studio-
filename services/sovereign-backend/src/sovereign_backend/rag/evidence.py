"""
Evidence block builder and integrity validation for Step 63.
"""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from sovereign_backend.rag.freshness import evaluate_source_freshness
from sovereign_backend.rag.models import MAX_EVIDENCE_TEXT_CHARS, estimate_tokens, utc_now_iso


def build_evidence_block(
    *,
    rag_run_id: str,
    candidate: dict[str, Any],
    source_status: str,
    included: bool = True,
    exclusion_reason: str | None = None,
) -> dict[str, Any]:
    text = (candidate.get("safe_snippet") or "")[:MAX_EVIDENCE_TEXT_CHARS]
    freshness = evaluate_source_freshness(
        staleness_state=candidate.get("staleness_state"),
        source_status=source_status,
    )
    return {
        "evidence_block_id": f"ev_{uuid.uuid4().hex[:14]}",
        "rag_run_id": rag_run_id,
        "retrieval_chunk_id": candidate["retrieval_chunk_id"],
        "collection_id": candidate["collection_id"],
        "source_id": candidate["source_id"],
        "source_revision_id": candidate["source_revision_id"],
        "source_title": candidate.get("source_title", ""),
        "source_format": candidate.get("source_format", ""),
        "heading_path": candidate.get("heading_path", ""),
        "source_locator": candidate.get("source_locator") or {},
        "evidence_text": text,
        "content_digest": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "retrieval_mode": (candidate.get("explanation") or {}).get("retrieval_mode", "hybrid"),
        "retrieval_rank": int(candidate.get("final_rank", 1)),
        "retrieval_scores": {
            "keyword_score": candidate.get("keyword_score"),
            "vector_score": candidate.get("vector_score"),
            "hybrid_score": candidate.get("hybrid_score"),
        },
        "freshness_state": freshness,
        "sensitivity": "internal",
        "injection_state": candidate.get("injection_state", "none"),
        "included": included,
        "exclusion_reason": exclusion_reason or candidate.get("exclusion_reason"),
        "token_estimate": estimate_tokens(text),
        "selected_at": utc_now_iso(),
    }
