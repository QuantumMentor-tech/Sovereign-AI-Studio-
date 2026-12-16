"""
Structured editorial review for Step 66: Sovereign Writing and Publishing Agent.
Never applies suggestions automatically.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.writing_agent.models import OriginalityState, SourceBindingInput
from sovereign_backend.agents.writing_agent.quotations import check_quotations
from sovereign_backend.agents.writing_agent.readability import analyze_readability
from sovereign_backend.agents.writing_agent.terminology import check_terminology


def run_editorial_review(
    *,
    draft_id: str,
    draft_revision_id: str,
    content: str,
    sources: list[SourceBindingInput],
    invalid_citations: list[str],
    originality_state: OriginalityState,
    terminology_rules: list[dict[str, object]],
    max_quote_words: int = 60,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    now = datetime.now(timezone.utc).isoformat()
    review_id = f"wrev-{uuid.uuid4().hex[:12]}"
    issues: list[dict[str, Any]] = []

    for bad_cit in invalid_citations:
        issues.append(
            {
                "issue_id": f"wiss-{uuid.uuid4().hex[:12]}",
                "review_id": review_id,
                "draft_id": draft_id,
                "category": "citations",
                "severity": "high",
                "location": "body",
                "description": f"Citation label '[{bad_cit}]' does not match any active bound source.",
                "suggested_change": "Bind the source or remove the unverified citation.",
                "requires_source": True,
                "status": "open",
                "created_at": now,
            }
        )

    for q_issue in check_quotations(content, sources, max_quote_words=max_quote_words):
        issues.append(
            {
                "issue_id": f"wiss-{uuid.uuid4().hex[:12]}",
                "review_id": review_id,
                "draft_id": draft_id,
                **q_issue,
                "status": "open",
                "created_at": now,
            }
        )

    for t_issue in check_terminology(content, terminology_rules):
        issues.append(
            {
                "issue_id": f"wiss-{uuid.uuid4().hex[:12]}",
                "review_id": review_id,
                "draft_id": draft_id,
                **t_issue,
                "status": "open",
                "created_at": now,
            }
        )

    if originality_state == OriginalityState.HIGH_OVERLAP:
        issues.append(
            {
                "issue_id": f"wiss-{uuid.uuid4().hex[:12]}",
                "review_id": review_id,
                "draft_id": draft_id,
                "category": "originality",
                "severity": "high",
                "location": "body",
                "description": "High lexical overlap with bound source text detected.",
                "suggested_change": "Rewrite in original phrasing and attribute ideas.",
                "requires_source": False,
                "status": "open",
                "created_at": now,
            }
        )

    readability = analyze_readability(content)
    review_meta = {
        "review_id": review_id,
        "draft_id": draft_id,
        "draft_revision_id": draft_revision_id,
        "readability": readability,
        "originality_state": originality_state.value,
        "created_at": now,
    }
    return review_meta, issues
