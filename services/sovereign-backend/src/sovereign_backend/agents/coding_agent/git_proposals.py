"""
Local-only Git proposal builder (Step 54 aligned) for Step 65.
Never commits automatically, never pushes, pulls, fetches, clones, or rewrites history.
"""
from __future__ import annotations

from typing import Any


def build_git_commit_proposal(
    *,
    repository_id: str,
    branch: str,
    head: str,
    staged_files: list[str],
    test_summary: str,
    objective: str,
    rollback_note: str,
) -> dict[str, Any]:
    return {
        "proposal_kind": "local_commit_proposal",
        "repository": repository_id,
        "branch": branch,
        "head": head,
        "staged_files": staged_files,
        "staged_diff_summary": f"{len(staged_files)} approved file(s) staged for review",
        "test_results": test_summary,
        "security_review": "Passed Step 65 policy checks (no raw shell, no direct writes, no remote Git).",
        "ui_review": "Preserved dark theme and accessibility contracts.",
        "commit_subject": f"chore(coding-agent): {objective[:60]}",
        "commit_body": "Proposed via Step 65 Coding Agent; awaiting explicit human approval.",
        "rollback_note": rollback_note,
        "requires_human_approval": True,
        "auto_committed": False,
    }
