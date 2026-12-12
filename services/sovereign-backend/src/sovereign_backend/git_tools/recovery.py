"""
Startup recovery for active Git operations and stale logical locks (Step 54).
"""
from __future__ import annotations

from sovereign_backend.git_tools.models import utc_now_iso
from sovereign_backend.git_tools.repository import GitToolsRepository


def recover_git_operations_on_startup(repo: GitToolsRepository) -> int:
    return repo.recover_interrupted_operations(utc_now_iso())
