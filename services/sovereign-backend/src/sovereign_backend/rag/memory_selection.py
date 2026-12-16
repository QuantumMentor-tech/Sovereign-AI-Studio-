"""
Unified memory selection across Steps 58 (session), 59 (long-term), and 60 (project)
for Step 63 RAG context assembly.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.long_term import LongTermMemoryService
from sovereign_backend.memory.project import ProjectMemoryService
from sovereign_backend.memory.service import SessionMemoryService
from sovereign_backend.rag.models import estimate_tokens


def select_rag_memories(
    *,
    db_path: str,
    session_id: str | None,
    project_id: str | None,
    workspace_id: str | None,
    user_profile_id: str = "default",
    disable_memory: bool = False,
    include_session_memory: bool = True,
    include_long_term_memory: bool = True,
    include_project_memory: bool = True,
    selected_memory_ids: list[str] | None = None,
    excluded_memory_ids: list[str] | None = None,
    context_window_tokens: int = 4096,
) -> list[dict[str, Any]]:
    if disable_memory:
        return []

    sel_set = set(selected_memory_ids or [])
    exc_set = set(excluded_memory_ids or [])
    selected: list[dict[str, Any]] = []

    if include_session_memory and session_id:
        sess_svc = SessionMemoryService(db_path)
        for item in sess_svc.repo.list_items(session_id, status="approved"):
            mid = item["memory_item_id"]
            if mid in exc_set:
                continue
            txt = f"{item['title']}: {item['safe_summary']}"
            selected.append({
                "memory_source": "session-memory",
                "memory_id": mid,
                "title": item["title"],
                "content": txt,
                "sensitivity": item.get("sensitivity_category", "internal"),
                "token_estimate": estimate_tokens(txt),
                "reason": "approved-session-memory",
            })

    if include_project_memory and project_id:
        proj_svc = ProjectMemoryService(db_path)
        plan = proj_svc.preview_context(
            project_id=project_id,
            context_window_tokens=context_window_tokens,
            workspace_id=workspace_id,
            include_manual_ids=list(sel_set),
            record_usage=False,
        )
        for item in plan["selected"]:
            mid = item["project_memory_id"]
            if mid in exc_set:
                continue
            txt = f"[{item['category']}] {item['title']}: {item['safe_summary']}"
            selected.append({
                "memory_source": "project-memory",
                "memory_id": mid,
                "title": item["title"],
                "content": txt,
                "sensitivity": "internal",
                "token_estimate": item["token_estimate"],
                "reason": item["selection_reason"],
            })

    if include_long_term_memory:
        ltm_svc = LongTermMemoryService(db_path)
        plan = ltm_svc.select_context(
            user_profile_id=user_profile_id,
            session_id=session_id or "rag",
            context_window_tokens=context_window_tokens,
            include_manual_ids=list(sel_set),
            record_usage=False,
        )
        for item in plan["selected"]:
            mid = item["long_term_memory_id"]
            if mid in exc_set:
                continue
            txt = f"[{item['category']}] {item['title']}: {item['statement']}"
            selected.append({
                "memory_source": "long-term-memory",
                "memory_id": mid,
                "title": item["title"],
                "content": txt,
                "sensitivity": item.get("sensitivity_category", "internal"),
                "token_estimate": item["estimated_tokens"],
                "reason": item["selection_reason"],
            })

    return selected
