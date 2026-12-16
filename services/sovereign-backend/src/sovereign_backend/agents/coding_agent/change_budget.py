"""
Change-budget enforcement for Step 65: Sovereign Coding Agent.
Models cannot widen budgets; only user-configured settings define upper bounds.
"""
from __future__ import annotations

from sovereign_backend.agents.coding_agent.models import (
    CodingAgentSettings,
    CodingChangeProposalInput,
)


def validate_change_budget(
    *,
    settings: CodingAgentSettings,
    files_to_modify: list[str],
    files_to_create: list[str],
    files_to_quarantine: list[str],
    proposed_changes: list[CodingChangeProposalInput],
) -> dict[str, int]:
    if len(files_to_modify) > settings.max_files_to_modify:
        raise ValueError("Change budget exceeded: too many files to modify.")
    if len(files_to_create) > settings.max_files_to_create:
        raise ValueError("Change budget exceeded: too many files to create.")
    if len(files_to_quarantine) > settings.max_files_to_quarantine:
        raise ValueError("Change budget exceeded: too many files to quarantine.")

    total_diff_lines = sum(len(c.diff_text.splitlines()) for c in proposed_changes)
    if total_diff_lines > settings.max_total_diff_lines:
        raise ValueError("Change budget exceeded: total diff lines exceed limit.")

    return {
        "maximum_files_to_modify": settings.max_files_to_modify,
        "maximum_files_to_create": settings.max_files_to_create,
        "maximum_files_to_quarantine": settings.max_files_to_quarantine,
        "maximum_total_diff_lines": settings.max_total_diff_lines,
        "maximum_execution_minutes": settings.max_execution_minutes,
        "maximum_test_minutes": settings.max_test_minutes,
        "actual_diff_lines": total_diff_lines,
    }
