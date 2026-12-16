"""
Contradiction recording for Step 68 (never hides conflicting evidence).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_contradiction_record(
    *,
    research_project_id: str,
    claim_id: str,
    source_ids: list[str],
    evidence_ids: list[str],
    safe_summary: str,
    possible_causes: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "research_contradiction_id": f"rcon-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "claim_id": claim_id,
        "source_ids": source_ids,
        "evidence_ids": evidence_ids,
        "disagreement_type": "factual",
        "safe_summary": safe_summary,
        "possible_causes": possible_causes or ["Different dates", "Different scopes"],
        "resolution_state": "unresolved",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
