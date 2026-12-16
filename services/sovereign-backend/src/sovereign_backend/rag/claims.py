"""
Claim extraction and classification for Step 63 grounded answers.
"""
from __future__ import annotations

import uuid
from typing import Any

from sovereign_backend.rag.models import CLAIM_TYPES, SUPPORT_STATES


def build_claim_record(
    *,
    rag_run_id: str,
    claim_text: str,
    claim_type: str = "factual",
    citation_labels: list[str] | None = None,
    support_state: str = "supported",
    confidence: str = "medium",
) -> dict[str, Any]:
    ctype = claim_type if claim_type in CLAIM_TYPES else "factual"
    sstate = support_state if support_state in SUPPORT_STATES else "unsupported"
    return {
        "claim_id": f"clm_{uuid.uuid4().hex[:14]}",
        "rag_run_id": rag_run_id,
        "claim_text": claim_text,
        "claim_type": ctype,
        "citation_labels": citation_labels or [],
        "support_state": sstate,
        "confidence": confidence,
    }
