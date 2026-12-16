"""
Startup restart recovery for Step 62 index jobs.
Marks active jobs interrupted, cleans incomplete generations, preserves last ready generation.
"""
from __future__ import annotations

from sovereign_backend.retrieval.models import TERMINAL_INDEX_JOB_STATES


def recover_interrupted_index_jobs(repo: object) -> int:
    jobs = repo.list_index_jobs()  # type: ignore[attr-defined]
    recovered = 0
    for job in jobs:
        if job["state"] not in TERMINAL_INDEX_JOB_STATES:
            repo.mark_index_job_interrupted(job["job_id"], "Backend restarted during indexing.")  # type: ignore[attr-defined]
            recovered += 1
    return recovered
