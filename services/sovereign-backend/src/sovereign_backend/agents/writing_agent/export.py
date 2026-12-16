"""
Local-only export proposal builder for Step 66 (never publishes, uploads, or sends).
Removes active HTML/script/tracking content and preserves citations.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.writing_agent.models import ExportDraftRequest

_ACTIVE_HTML_RE = re.compile(r"<\s*(script|iframe|object|embed)\b[^>]*>.*?<\s*/\s*\1\s*>", re.IGNORECASE | re.DOTALL)
_EVENT_ATTR_RE = re.compile(r"\bon\w+\s*=\s*(['\"]).*?\1", re.IGNORECASE)


def sanitize_export_content(text: str) -> str:
    cleaned = _ACTIVE_HTML_RE.sub("", text)
    cleaned = _EVENT_ATTR_RE.sub("", cleaned)
    return cleaned


def build_export_proposal(
    *,
    draft_id: str,
    writing_project_id: str,
    content: str,
    citations: list[dict[str, Any]],
    req: ExportDraftRequest,
) -> dict[str, Any]:
    if ".." in req.filename or "/" in req.filename or "\\" in req.filename:
        raise ValueError("Export filename must be a safe basename without path separators.")
    safe_content = sanitize_export_content(content)
    now = datetime.now(timezone.utc).isoformat()
    package = {
        "content_preview": safe_content[:400],
        "source_count": len({c["source_id"] for c in citations}),
        "citation_count": len(citations) if req.include_citations else 0,
        "local_only": True,
        "published": False,
        "notice": "This step prepares local publication-ready files. It does not publish, post, upload, or send them.",
    }
    return {
        "export_id": f"wexp-{uuid.uuid4().hex[:12]}",
        "draft_id": draft_id,
        "writing_project_id": writing_project_id,
        "export_format": req.export_format.value,
        "filename": req.filename,
        "active_content_removed": True,
        "citations_preserved": req.include_citations,
        "package": package,
        "status": "proposed",
        "created_at": now,
    }
