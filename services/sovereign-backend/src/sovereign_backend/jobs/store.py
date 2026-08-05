"""
In-memory job store with bounded retention.
Retains up to 200 jobs. Evicts oldest terminal jobs first.
Never evicts queued or running jobs.
"""
from __future__ import annotations
from collections import OrderedDict
from typing import Any

from sovereign_backend.jobs.models import JobRecord, TERMINAL_STATES

MAX_RETAINED_JOBS = 200

__all__ = ["JobStore"]


class JobStore:
    def __init__(self, max_retained: int = MAX_RETAINED_JOBS) -> None:
        self._max = max_retained
        # job_id -> JobRecord, ordered by insertion
        self._jobs: OrderedDict[str, JobRecord] = OrderedDict()
        # client_request_id -> job_id for idempotency
        self._idempotency: dict[str, str] = {}

    def add(self, record: JobRecord) -> None:
        self._jobs[record.job_id] = record
        self._idempotency[record.client_request_id] = record.job_id
        self._evict_if_needed()

    def get(self, job_id: str) -> JobRecord | None:
        return self._jobs.get(job_id)

    def lookup_by_request_id(self, client_request_id: str) -> JobRecord | None:
        job_id = self._idempotency.get(client_request_id)
        if job_id is None:
            return None
        return self._jobs.get(job_id)

    def list_recent(
        self,
        limit: int = 20,
        state_filter: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return newest-first list of public job snapshots."""
        items = list(self._jobs.values())
        items.reverse()  # newest first
        if state_filter is not None:
            items = [j for j in items if j.state == state_filter]
        return [j.to_public() for j in items[:limit]]

    def _evict_if_needed(self) -> None:
        while len(self._jobs) > self._max:
            # Evict oldest terminal job
            for job_id, record in self._jobs.items():
                if record.is_terminal:
                    del self._jobs[job_id]
                    self._idempotency.pop(record.client_request_id, None)
                    break
            else:
                # No terminal job to evict — stop (never evict active jobs)
                break

    @property
    def size(self) -> int:
        return len(self._jobs)
