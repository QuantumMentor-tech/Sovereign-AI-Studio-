"""
Sanitized JSON and Markdown export for Step 60: Project and Workspace Memory.
Never exports private canonical paths, credentials, hidden reasoning, full files, or raw Git objects.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.memory.project.models import PROJECT_MEMORY_POLICY_VERSION, utc_now_iso


def build_project_export(
    *,
    project_id: str,
    items: list[dict[str, Any]],
    decisions: list[dict[str, Any]],
    conflicts: list[dict[str, Any]],
    export_format: str = "json",
) -> tuple[str, str, int, int]:
    fmt = (export_format or "json").strip().lower()
    if fmt not in {"json", "markdown"}:
        raise ValueError(f"Unsupported export_format '{fmt}'. Expected 'json' or 'markdown'.")

    clean_items = [it for it in items if it.get("status") != "deleted"]
    if fmt == "json":
        payload = {
            "policy_version": PROJECT_MEMORY_POLICY_VERSION,
            "project_id": project_id,
            "exported_at": utc_now_iso(),
            "item_count": len(clean_items),
            "decision_count": len(decisions),
            "items": clean_items,
            "decisions": decisions,
            "conflicts": conflicts,
        }
        content = json.dumps(payload, indent=2, sort_keys=True)
    else:
        lines = [
            f"# Project Memory Export ({project_id})",
            f"Policy Version: {PROJECT_MEMORY_POLICY_VERSION}",
            f"Items: {len(clean_items)} | Architecture Decisions: {len(decisions)}",
            "",
            "## Memory Items",
        ]
        for it in clean_items:
            lines.append(f"- **[{it['category']}] {it['title']}** ({it['scope_type']}, {it['staleness_state']}): {it['safe_summary']}")
        lines.append("")
        lines.append("## Architecture Decisions")
        for d in decisions:
            lines.append(f"- **{d['title']}** [{d['status']}]: {d['decision']}")
        content = "\n".join(lines)

    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return content, digest, len(clean_items), len(decisions)
