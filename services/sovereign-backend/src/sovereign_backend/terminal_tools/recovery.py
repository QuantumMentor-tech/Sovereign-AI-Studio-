"""
Backend restart orphan recovery for Step 53 terminal executions.
"""
from __future__ import annotations

from sovereign_backend.terminal_tools.models import utc_now_iso
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository


def recover_orphaned_terminal_executions(repo: TerminalToolsRepository) -> int:
    return repo.mark_active_executions_interrupted(utc_now_iso())
