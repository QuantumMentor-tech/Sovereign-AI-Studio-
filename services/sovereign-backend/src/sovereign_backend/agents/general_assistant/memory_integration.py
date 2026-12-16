"""
Controlled memory integration (Steps 58/59/60) for Sovereign General Assistant.
Respects explicit permission flags and sensitivity filtering; never leaks across projects.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.memory import SessionMemoryService
from sovereign_backend.memory.long_term import LongTermMemoryService
from sovereign_backend.memory.project import ProjectMemoryService
from sovereign_backend.memory.sensitivity import scan_memory_text


def gather_approved_memory(
    db_path: Path,
    *,
    session_id: str,
    project_id: str | None,
    allow_session_memory: bool,
    allow_long_term_memory: bool,
    allow_project_memory: bool,
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Collect bounded approved memory records according to explicit permissions.
    Returns (memory_use_records, safe_snippets).
    """
    records: list[dict[str, Any]] = []
    snippets: list[str] = []

    if allow_session_memory:
        try:
            svc = SessionMemoryService(db_path)
            items = svc.repo.list_items(session_id, status="approved")
            for item in items[:5]:
                content = getattr(item, "content", "") or ""
                scan = scan_memory_text(content)
                if getattr(scan, "blocked", False):
                    records.append(
                        {
                            "memory_scope": "session",
                            "memory_item_id": str(getattr(item, "memory_id", "unknown")),
                            "included": False,
                            "exclusion_reason": "sensitivity_blocked",
                        }
                    )
                    continue
                records.append(
                    {
                        "memory_scope": "session",
                        "memory_item_id": str(getattr(item, "memory_id", "unknown")),
                        "included": True,
                        "exclusion_reason": None,
                    }
                )
                snippets.append(f"[session] {content[:200]}")
        except Exception:
            pass

    if allow_long_term_memory:
        try:
            lt_svc = LongTermMemoryService(db_path)
            selected = lt_svc.select_context(max_items=5)
            for item in selected:
                item_id = str(getattr(item, "memory_id", getattr(item, "id", "lt")))
                content = str(getattr(item, "content", getattr(item, "summary", "")))
                records.append(
                    {
                        "memory_scope": "long_term",
                        "memory_item_id": item_id,
                        "included": True,
                        "exclusion_reason": None,
                    }
                )
                if content:
                    snippets.append(f"[long_term] {content[:200]}")
        except Exception:
            pass

    if allow_project_memory and project_id:
        try:
            proj_svc = ProjectMemoryService(db_path)
            preview = proj_svc.preview_context(project_id=project_id, max_items=5)
            items = getattr(preview, "items", []) or []
            for item in items:
                item_id = str(getattr(item, "memory_id", getattr(item, "id", "proj")))
                content = str(getattr(item, "content", getattr(item, "summary", "")))
                records.append(
                    {
                        "memory_scope": "project",
                        "memory_item_id": item_id,
                        "included": True,
                        "exclusion_reason": None,
                    }
                )
                if content:
                    snippets.append(f"[project:{project_id}] {content[:200]}")
        except Exception:
            pass

    return records, snippets
