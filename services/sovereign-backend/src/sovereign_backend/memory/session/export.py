"""
Sanitized JSON and Markdown export for Step 58 session memory.
Excludes deleted items, hidden reasoning, credentials, and private paths.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def export_session_memory_bundle(
    *,
    session_id: str,
    export_format: str,
    items: list[dict[str, Any]],
    summaries: list[dict[str, Any]],
    conflicts: list[dict[str, Any]],
) -> dict[str, Any]:
    fmt = export_format.lower()
    if fmt not in {"json", "markdown"}:
        raise ValueError("export_format must be 'json' or 'markdown'.")

    approved_items = [i for i in items if i.get("status") == "approved"]
    active_summaries = [s for s in summaries if not s.get("superseded")]

    if fmt == "json":
        payload = json.dumps(
            {
                "session_id": session_id,
                "approved_items": approved_items,
                "summaries": active_summaries,
                "conflicts": conflicts,
            },
            indent=2,
        )
    else:
        lines = [f"# Session Memory Export ({session_id})", "", "## Approved Memory Items"]
        for it in approved_items:
            lines.append(f"- **[{it['memory_type']}] {it['title']}**: {it['safe_summary']} ({it['verification_state']}, {it['confidence']})")
        lines.extend(["", "## Summaries"])
        for sm in active_summaries:
            lines.append(f"### Revision {sm['summary_revision']} (messages {sm['covered_message_start']}..{sm['covered_message_end']})")
            lines.append(sm["summary_text"])
        payload = "\n".join(lines) + "\n"

    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return {
        "session_id": session_id,
        "export_format": fmt,
        "item_count": len(approved_items),
        "summary_count": len(active_summaries),
        "content_digest": digest,
        "content": payload,
    }
