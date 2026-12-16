"""
Startup restart recovery for Step 61 ingestion jobs.
Marks active/interrupted jobs without auto-resuming or duplicating revisions.
"""
from __future__ import annotations

from sovereign_backend.knowledge.models import TERMINAL_INGESTION_STATES


def recover_interrupted_jobs(repo: object) -> int:
    jobs = repo.list_jobs()  # type: ignore[attr-defined]
    recovered = 0
    for job in jobs:
        if job["state"] not in TERMINAL_INGESTION_STATES:
            repo.mark_job_interrupted(job["job_id"], "Backend restarted during ingestion.")  # type: ignore[attr-defined]
            recovered += 1
    return recovered
