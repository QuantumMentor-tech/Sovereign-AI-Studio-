"""
Sanitized JSON and Markdown export for Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.memory.long_term.models import LONG_TERM_MEMORY_POLICY_VERSION, utc_now_iso


def build_sanitized_export(
    *,
    user_profile_id: str,
    items: list[dict[str, Any]],
    export_format: str = "json",
) -> tuple[str, str, int]:
    """
    Returns (serialized_content, sha256_digest, item_count).
    Never exports deleted items, credentials, or raw session logs.
    """
    fmt = (export_format or "json").strip().lower()
    if fmt not in {"json", "markdown"}:
        raise ValueError(f"Unsupported export_format '{fmt}'. Expected 'json' or 'markdown'.")

    exportable = [
        {
            "long_term_memory_id": item["long_term_memory_id"],
            "category": item["category"],
            "scope": item["scope"],
            "scope_target": item.get("scope_target"),
            "title": item["title"],
            "statement": item["statement"],
            "structured_value": item.get("structured_value", {}),
            "confidence": item["confidence"],
            "verification_state": item["verification_state"],
            "sensitivity_category": item["sensitivity_category"],
            "context_eligibility": item["context_eligibility"],
            "priority": item["priority"],
            "status": item["status"],
            "expiration_policy": item["expiration_policy"],
            "expires_at": item.get("expires_at"),
            "revision": item["revision"],
        }
        for item in items
        if item.get("status") != "deleted"
    ]

    if fmt == "json":
        payload = {
            "policy_version": LONG_TERM_MEMORY_POLICY_VERSION,
            "user_profile_id": user_profile_id,
            "exported_at": utc_now_iso(),
            "item_count": len(exportable),
            "items": exportable,
        }
        content = json.dumps(payload, indent=2, sort_keys=True)
    else:
        lines = [
            f"# Long-Term Memory Export ({user_profile_id})",
            f"Policy Version: {LONG_TERM_MEMORY_POLICY_VERSION}",
            f"Items: {len(exportable)}",
            "",
        ]
        for entry in exportable:
            scope_str = entry["scope"] if not entry["scope_target"] else f"{entry['scope']}:{entry['scope_target']}"
            lines.append(f"## [{entry['category']}] {entry['title']}")
            lines.append(f"- Scope: {scope_str}")
            lines.append(f"- Priority: {entry['priority']} | Eligibility: {entry['context_eligibility']} | Sensitivity: {entry['sensitivity_category']}")
            lines.append(f"- Statement: {entry['statement']}")
            lines.append("")
        content = "\n".join(lines)

    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return content, digest, len(exportable)
