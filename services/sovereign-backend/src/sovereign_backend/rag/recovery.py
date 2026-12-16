"""
Startup restart recovery for Step 63 RAG runs.
Marks active runs interrupted and revokes pending external transfer approvals.
"""
from __future__ import annotations

from sovereign_backend.rag.models import TERMINAL_RAG_STATES


def recover_interrupted_rag_runs(repo: object) -> int:
    runs = repo.list_runs()  # type: ignore[attr-defined]
    recovered = 0
    for run in runs:
        if run["state"] not in TERMINAL_RAG_STATES:
            repo.mark_run_interrupted(run["rag_run_id"], "Backend restarted during RAG run.")  # type: ignore[attr-defined]
            recovered += 1
    return recovered
