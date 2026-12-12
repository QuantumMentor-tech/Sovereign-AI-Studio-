"""
Deterministic sandbox cleanup for Step 53.
"""
from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from sovereign_backend.terminal_tools.models import SandboxCleanupRecord, utc_now_iso
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository


def cleanup_sandbox_directory(
    repo: TerminalToolsRepository,
    *,
    execution_id: str,
    sandbox_base_dir: Path,
) -> SandboxCleanupRecord:
    status = "completed"
    detail = "Sandbox ephemeral directories removed."
    try:
        if sandbox_base_dir.exists():
            shutil.rmtree(sandbox_base_dir, ignore_errors=False)
    except Exception as exc:
        status = "failed"
        detail = str(exc)[:300]

    rec = SandboxCleanupRecord(
        cleanup_id=f"sbclean_{uuid.uuid4().hex[:12]}",
        execution_id=execution_id,
        status=status,
        detail=detail,
        cleaned_at=utc_now_iso(),
    )
    repo.record_cleanup(rec)
    return rec
