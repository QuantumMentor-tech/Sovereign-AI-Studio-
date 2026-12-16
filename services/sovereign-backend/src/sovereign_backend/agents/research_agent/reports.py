"""
Immutable research report revision builder for Step 68.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any


def build_research_report(
    *,
    research_project_id: str,
    title: str,
    synthesis: dict[str, Any],
) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    report_id = f"rrep-{uuid.uuid4().hex[:12]}"
    digest = hashlib.sha256(
        json.dumps(synthesis, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return {
        "research_report_id": report_id,
        "research_project_id": research_project_id,
        "revision": 1,
        "title": title,
        "executive_summary": synthesis["conclusion"],
        "method": "Local-first evidence extraction and citation-validated synthesis.",
        "findings": synthesis["key_findings"],
        "claims": synthesis["key_findings"],
        "contradictions": synthesis["contradictions"],
        "limitations": synthesis["limitations"],
        "gaps": synthesis["gaps"],
        "conclusion": synthesis["conclusion"],
        "citations": synthesis["citations"],
        "content_digest": digest,
        "created_at": now,
        "updated_at": now,
    }
