"""
Citation extraction and validation for Step 66: Sovereign Writing and Publishing Agent.
Never fabricates citations or cites inactive sources.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.writing_agent.models import SourceBindingInput

_CITATION_LABEL_RE = re.compile(r"\[([A-Za-z0-9_-]{1,24})\]")


def validate_draft_citations(
    *,
    draft_id: str,
    content: str,
    sources: list[SourceBindingInput],
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Validate citation markers in draft content against active bound sources.
    Returns (citation_records, invalid_labels).
    """
    active_by_id = {s.source_id: s for s in sources if s.active}
    now = datetime.now(timezone.utc).isoformat()
    records: list[dict[str, Any]] = []
    invalid_labels: list[str] = []

    found_labels = list(dict.fromkeys(_CITATION_LABEL_RE.findall(content)))
    for label in found_labels:
        if label in active_by_id:
            src = active_by_id[label]
            records.append(
                {
                    "citation_id": f"wcit-{uuid.uuid4().hex[:12]}",
                    "draft_id": draft_id,
                    "source_id": src.source_id,
                    "source_revision": src.source_revision,
                    "citation_label": f"[{label}]",
                    "locator": "excerpt",
                    "citation_style": "inline-source-labels",
                    "valid": True,
                    "created_at": now,
                }
            )
        else:
            invalid_labels.append(label)

    return records, invalid_labels
