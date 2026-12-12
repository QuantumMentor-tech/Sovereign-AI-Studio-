"""
Converts detected sandbox changes into Step 52 ChangeProposalRecords.
Never mutates the host workspace directly.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.workspace_tools.models import ChangeProposalRecord


def import_sandbox_changes_as_proposals(
    *,
    workspace_tools_service: Any,
    workspace_root_id: str,
    changes: list[dict[str, Any]],
) -> list[ChangeProposalRecord]:
    created_proposals: list[ChangeProposalRecord] = []
    for ch in changes:
        kind = ch["change_kind"]
        rel = ch["relative_path"]
        if kind == "created":
            created_proposals.append(
                workspace_tools_service.proposals.propose_create_text(
                    workspace_root_id=workspace_root_id,
                    relative_path=rel,
                    content=ch["content_text"] or "",
                )
            )
        elif kind == "modified":
            created_proposals.append(
                workspace_tools_service.proposals.propose_replace_text(
                    workspace_root_id=workspace_root_id,
                    relative_path=rel,
                    new_content=ch["content_text"] or "",
                    expected_revision_digest=ch["old_digest"] or "",
                )
            )
        elif kind == "removed":
            created_proposals.append(
                workspace_tools_service.proposals.propose_simple_fs_op(
                    workspace_root_id=workspace_root_id,
                    operation_kind="quarantine",
                    relative_path=rel,
                )
            )
    return created_proposals
