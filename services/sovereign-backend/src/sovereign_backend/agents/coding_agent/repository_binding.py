"""
Repository binding and safety validation for Step 65: Sovereign Coding Agent.
Blocks detached HEAD, conflicted repositories, active rebase/merge/revert/cherry-pick,
and ForgeMind Studio / NanoText-Core repositories unless explicitly authorized.
"""
from __future__ import annotations

from sovereign_backend.agents.coding_agent.models import RepositoryBindingInput


def validate_repository_binding(binding: RepositoryBindingInput) -> None:
    if binding.is_forgemind:
        raise PermissionError(
            "ForgeMind Studio and NanoText-Core repositories are blocked in Step 65."
        )
    if binding.detached_head:
        raise ValueError("Detached HEAD state is unsupported for Coding Agent mutations.")
    if binding.conflicted:
        raise ValueError("Conflicted repository state blocks Coding Agent mutations.")
    if binding.in_progress_op:
        raise ValueError(
            f"In-progress Git operation '{binding.in_progress_op}' blocks Coding Agent mutations."
        )
