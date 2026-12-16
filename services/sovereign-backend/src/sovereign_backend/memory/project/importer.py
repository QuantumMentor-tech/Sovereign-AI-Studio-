"""
Previewed, sanitized, transactional import for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.memory.project.categories import (
    get_category_spec,
    validate_context_eligibility,
    validate_priority,
)
from sovereign_backend.memory.project.manual_creation import (
    ProjectMemorySafetyError,
    validate_manual_payload,
)
from sovereign_backend.memory.project.models import DEFAULT_PRIORITY
from sovereign_backend.memory.project.ownership import OwnershipValidationError, validate_ownership


def evaluate_project_import(
    *,
    target_project_id: str,
    content: str,
    import_format: str,
    existing_items: list[dict[str, Any]],
    workspace_map: dict[str, str] | None = None,
    repository_map: dict[str, str] | None = None,
) -> dict[str, Any]:
    if (import_format or "json").strip().lower() != "json":
        raise ValueError("Only 'json' import format is supported.")
    data = json.loads(content)
    raw_items = data.get("items", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()

    existing_keys = {
        (it["category"], it["title"].strip().lower(), it["safe_summary"].strip().lower())
        for it in existing_items
        if it.get("status") != "deleted"
    }
    ws_map = workspace_map or {}
    repo_map = repository_map or {}

    accepted: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []

    for idx, raw in enumerate(raw_items):
        if not isinstance(raw, dict):
            blocked.append({"index": idx, "reason": "invalid_entry"})
            continue
        src_proj = raw.get("project_id")
        if src_proj and src_proj != target_project_id:
            blocked.append({"index": idx, "title": raw.get("title", ""), "reason": "foreign_project_id_rejected"})
            continue
        raw_ws = raw.get("workspace_id")
        mapped_ws = ws_map.get(raw_ws, raw_ws) if raw_ws else None
        raw_repo = raw.get("repository_id")
        mapped_repo = repo_map.get(raw_repo, raw_repo) if raw_repo else None
        if raw_ws and raw_ws not in ws_map and src_proj and src_proj != target_project_id:
            blocked.append({"index": idx, "title": raw.get("title", ""), "reason": "unmapped_foreign_workspace_id"})
            continue

        try:
            cat = str(raw.get("category") or "")
            spec = get_category_spec(cat)
            _, clean_scope, clean_ws, clean_repo = validate_ownership(
                project_id=target_project_id,
                scope_type=str(raw.get("scope_type") or "project"),
                workspace_id=mapped_ws,
                repository_id=mapped_repo,
                requires_workspace_or_repo=spec.requires_workspace_or_repo,
            )
            title, summary, sv = validate_manual_payload(
                category=cat,
                title=str(raw.get("title") or ""),
                safe_summary=str(raw.get("safe_summary") or ""),
                structured_value=raw.get("structured_value") if isinstance(raw.get("structured_value"), dict) else {},
            )
            prio = validate_priority(int(raw.get("priority", DEFAULT_PRIORITY)))
            elig = validate_context_eligibility(raw.get("context_eligibility"), cat)
        except (OwnershipValidationError, ProjectMemorySafetyError, ValueError) as exc:
            blocked.append({"index": idx, "title": raw.get("title", ""), "reason": str(exc)})
            continue

        key = (cat, title.lower(), summary.lower())
        if key in existing_keys:
            skipped.append({"index": idx, "title": title, "reason": "duplicate_project_memory"})
            continue
        existing_keys.add(key)
        accepted.append({
            "category": cat,
            "scope_type": clean_scope,
            "workspace_id": clean_ws,
            "repository_id": clean_repo,
            "title": title,
            "safe_summary": summary,
            "structured_value": sv,
            "priority": prio,
            "context_eligibility": elig,
        })

    return {
        "content_digest": digest,
        "total_candidates": len(raw_items),
        "accepted": accepted,
        "skipped": skipped,
        "blocked": blocked,
    }
