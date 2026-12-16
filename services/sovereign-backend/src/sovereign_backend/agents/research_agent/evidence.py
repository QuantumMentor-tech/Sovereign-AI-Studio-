"""
Bounded evidence extraction (max 3,000 chars) with prompt-injection defense for Step 68.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.policy import detect_prompt_injection

MAX_EVIDENCE_CHARS = 3000


def build_evidence_record(
    *,
    research_project_id: str,
    research_source_id: str,
    source_revision: str,
    source_locator: str,
    evidence_type: str,
    raw_text: str,
) -> dict[str, Any]:
    bounded = raw_text[:MAX_EVIDENCE_CHARS]
    injection_state = detect_prompt_injection(bounded)
    return {
        "research_evidence_id": f"revid-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "research_source_id": research_source_id,
        "source_revision": source_revision,
        "source_locator": source_locator,
        "evidence_type": evidence_type,
        "evidence_text": bounded,
        "content_digest": hashlib.sha256(bounded.encode("utf-8")).hexdigest(),
        "claim_relevance": "direct",
        "strength": "acceptable",
        "limitations": "",
        "freshness_state": "stable",
        "injection_state": injection_state,
        "accepted": injection_state == "none",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
