"""
Meeting agenda and meeting notes builders for Step 67 (no calendar scheduling).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.business_agent.models import (
    CreateMeetingAgendaRequest,
    CreateMeetingNotesRequest,
)


def build_meeting_agenda(req: CreateMeetingAgendaRequest) -> dict[str, Any]:
    return {
        "meeting_agenda_id": f"bmag-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "title": req.title,
        "objective": req.objective,
        "participants": req.participants,
        "date_reference": req.date_reference,
        "duration": req.duration,
        "topics": req.topics,
        "preparation": [],
        "decisions_needed": [],
        "materials": [],
        "owner": None,
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def build_meeting_notes(req: CreateMeetingNotesRequest) -> dict[str, Any]:
    return {
        "meeting_notes_id": f"bmn-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "title": req.title,
        "participants": req.participants,
        "date_reference": None,
        "summary": req.summary,
        "discussion_points": [],
        "decisions": req.decisions,
        "action_items": req.action_items,
        "risks": [],
        "open_questions": [],
        "source_references": [],
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
