"""
Knowledge collection and source allowlist/blocklist resolution for Step 63.
Blocklists always win over automatic selection.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.knowledge.repository import KnowledgeRepository


def resolve_authorized_collections(
    knowledge_repo: KnowledgeRepository,
    *,
    rag_mode: str,
    project_id: str | None,
    workspace_id: str | None,
    selected_collection_ids: list[str],
    blocked_collection_ids: set[str],
) -> list[str]:
    if rag_mode == "disabled":
        return []
    if rag_mode == "manual":
        candidates = list(selected_collection_ids)
    else:
        candidates = list(selected_collection_ids)
        if not candidates:
            for col in knowledge_repo.list_collections(status="active"):
                if col["scope"] == "project" and project_id and col["project_id"] == project_id:
                    candidates.append(col["knowledge_collection_id"])
                elif col["scope"] == "workspace" and project_id and workspace_id and col["project_id"] == project_id and col["workspace_id"] == workspace_id:
                    candidates.append(col["knowledge_collection_id"])

    authorized: list[str] = []
    for cid in candidates:
        if cid in blocked_collection_ids:
            continue
        col = knowledge_repo.get_collection(cid)
        if col is None or col["status"] != "active":
            continue
        if col["scope"] == "project" and project_id and col["project_id"] != project_id:
            raise PermissionError("Cross-project collection access is forbidden.")
        if col["scope"] == "workspace" and workspace_id and col["workspace_id"] != workspace_id:
            raise PermissionError("Cross-workspace collection access is forbidden.")
        authorized.append(cid)
    return authorized
