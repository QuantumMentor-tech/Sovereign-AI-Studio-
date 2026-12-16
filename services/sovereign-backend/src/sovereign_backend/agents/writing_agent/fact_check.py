"""
Factual claim extraction and support mapping for Step 66.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any


def extract_and_check_claims(
    *,
    draft_id: str,
    draft_revision_id: str,
    content: str,
    valid_citations: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    now = datetime.now(timezone.utc).isoformat()
    cit_by_label = {c["citation_label"]: c["citation_id"] for c in valid_citations}
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", content) if len(s.strip()) > 12]
    claims: list[dict[str, Any]] = []
    for sent in sentences[:20]:
        matched_cit_id = None
        for label, cid in cit_by_label.items():
            if label in sent:
                matched_cit_id = cid
                break
        claims.append(
            {
                "claim_id": f"wclm-{uuid.uuid4().hex[:12]}",
                "draft_id": draft_id,
                "draft_revision_id": draft_revision_id,
                "claim_text": sent[:500],
                "support_status": "supported" if matched_cit_id else "unsupported",
                "citation_id": matched_cit_id,
                "created_at": now,
            }
        )
    return claims
