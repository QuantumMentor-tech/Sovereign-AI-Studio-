"""
Safe retrieval query construction for Step 63.
Strips credentials/private paths; never includes hidden reasoning or system secrets.
"""
from __future__ import annotations

from sovereign_backend.memory.sensitivity import scan_memory_text


def construct_safe_retrieval_query(
    *,
    user_query: str,
    task_objective: str | None = None,
    project_terms: list[str] | None = None,
) -> str:
    parts = [(user_query or "").strip()]
    if task_objective and task_objective.strip():
        parts.append(task_objective.strip())
    if project_terms:
        parts.extend(t.strip() for t in project_terms if t.strip())
    combined = " ".join(p for p in parts if p)
    _, reasons = scan_memory_text(combined)
    if "credential_like_content_blocked" in reasons or "private_filesystem_path_blocked" in reasons:
        raise PermissionError("Query contains credential-like content or private filesystem paths.")
    return combined[:2000]
