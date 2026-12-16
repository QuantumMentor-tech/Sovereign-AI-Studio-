"""
Outline builder for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.writing_agent.models import (
    CreateOutlineRequest,
    OutlineRecord,
    OutlineSection,
)


def build_outline(
    *,
    writing_project_id: str,
    req: CreateOutlineRequest,
) -> OutlineRecord:
    now = datetime.now(timezone.utc).isoformat()
    sections = req.sections or [
        OutlineSection(
            heading="Introduction",
            purpose="Introduce topic and audience context",
            estimated_length=max(100, req.word_budget // 4),
        ),
        OutlineSection(
            heading="Core Analysis",
            purpose="Present source-grounded key points",
            estimated_length=max(200, req.word_budget // 2),
        ),
        OutlineSection(
            heading="Conclusion",
            purpose="Summarize takeaways and next steps",
            estimated_length=max(100, req.word_budget // 4),
        ),
    ]
    return OutlineRecord(
        outline_id=f"wout-{uuid.uuid4().hex[:12]}",
        writing_project_id=writing_project_id,
        current_revision=1,
        status="outline-review",
        title=req.title,
        thesis_or_objective=req.thesis_or_objective,
        sections=sections,
        word_budget=req.word_budget,
        created_at=now,
        updated_at=now,
    )
