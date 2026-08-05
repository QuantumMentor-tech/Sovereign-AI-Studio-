"""
Job manager — owns task registry, job store, queue, and worker pool.
One instance per FastAPI application.
"""
from __future__ import annotations
import asyncio
import json
import logging
import uuid
from typing import Any

from sovereign_backend.jobs.errors import (
    ERR_TASK_NOT_FOUND, ERR_TASK_DISABLED, ERR_JOB_QUEUE_FULL,
    ERR_IDEMPOTENCY_CONFLICT, ERR_JOB_NOT_FOUND, ERR_JOB_EXECUTION_FAILED,
    ERR_JOB_TIMED_OUT, ERR_JOB_RESULT_TOO_LARGE, ERR_SERVICE_SHUTTING_DOWN,
    ERR_JOB_PARAMETERS_TOO_LARGE, ERR_INTERNAL_JOB_ERROR,
    get_job_safe_message,
)
from sovereign_backend.jobs.models import JobRecord, new_job_id, TERMINAL_STATES
from sovereign_backend.jobs.serialization import check_result_size, check_parameter_size
from sovereign_backend.jobs.store import JobStore

logger = logging.getLogger(__name__)
MAX_QUEUE_SIZE = 100
SHUTDOWN_GRACE_SECONDS = 5

__all__ = ["JobManager"]


class JobManager:
    def __init__(self, registry: Any) -> None:
        self._registry = registry
        self._store = JobStore()
        self._queue: asyncio.Queue[JobRecord] = asyncio.Queue(maxsize=MAX_QUEUE_SIZE)
        self._shutting_down = False

    @property
    def queue(self) -> asyncio.Queue[JobRecord]:
        return self._queue

    @property
    def store(self) -> JobStore:
        return self._store

    # ── Submission ────────────────────────────────────────────────────────────

    def submit(
        self,
        client_request_id: str,
        task_type: str,
        task_version: str,
        parameters: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate and enqueue a job. Returns public job snapshot or raises."""

        if self._shutting_down:
            raise ValueError(ERR_SERVICE_SHUTTING_DOWN)

        # Idempotency check
        existing = self._store.lookup_by_request_id(client_request_id)
        if existing is not None:
            if existing.task_type == task_type and existing.task_version == task_version:
                return existing.to_public()
            raise ValueError(ERR_IDEMPOTENCY_CONFLICT)

        # Resolve task
        task_def = self._registry.resolve(task_type, task_version)
        if task_def is None:
            raise ValueError(ERR_TASK_NOT_FOUND)
        if not task_def.enabled:
            raise ValueError(ERR_TASK_DISABLED)

        # Parameter size check
        try:
            check_parameter_size(parameters)
        except ValueError as e:
            raise ValueError(str(e)) from e

        # Queue capacity check (non-blocking)
        if self._queue.full():
            raise ValueError(ERR_JOB_QUEUE_FULL)

        # Create job record
        job_id = new_job_id()
        record = JobRecord(
            job_id=job_id,
            client_request_id=client_request_id,
            task_type=task_type,
            task_version=task_version,
            parameters=parameters,
            timeout_seconds=task_def.timeout_seconds,
        )
        self._store.add(record)

        # Enqueue (should not block since we already checked capacity)
        try:
            self._queue.put_nowait(record)
        except asyncio.QueueFull:
            record.transition_failed(ERR_JOB_QUEUE_FULL, get_job_safe_message(ERR_JOB_QUEUE_FULL))
            raise ValueError(ERR_JOB_QUEUE_FULL)

        return record.to_public()

    # ── Execution ─────────────────────────────────────────────────────────────

    async def execute_job(self, record: JobRecord) -> None:
        """Execute one job. Called by workers. Handles timeout and result validation."""
        if self._shutting_down:
            record.transition_failed(ERR_SERVICE_SHUTTING_DOWN, get_job_safe_message(ERR_SERVICE_SHUTTING_DOWN))
            return

        task_def = self._registry.resolve(record.task_type, record.task_version)
        if task_def is None:
            record.transition_failed(ERR_TASK_NOT_FOUND, get_job_safe_message(ERR_TASK_NOT_FOUND))
            return

        record.transition_running()

        try:
            result = await asyncio.wait_for(
                task_def.handler(record.parameters),
                timeout=float(record.timeout_seconds),
            )
        except asyncio.TimeoutError:
            record.transition_timed_out()
            return
        except asyncio.CancelledError:
            record.transition_failed(ERR_SERVICE_SHUTTING_DOWN, get_job_safe_message(ERR_SERVICE_SHUTTING_DOWN))
            raise
        except Exception as exc:
            record.transition_failed(ERR_JOB_EXECUTION_FAILED, get_job_safe_message(ERR_JOB_EXECUTION_FAILED))
            logger.error('{"event": "job_execution_error", "error_type": "%s"}', type(exc).__name__)
            return

        # Validate result
        if not isinstance(result, dict):
            record.transition_failed(ERR_JOB_RESULT_TOO_LARGE, get_job_safe_message("job_result_invalid"))
            return

        try:
            check_result_size(result)
        except ValueError as e:
            code = str(e)
            record.transition_failed(code, get_job_safe_message(code))
            return

        record.transition_succeeded(result)

    # ── Queries ───────────────────────────────────────────────────────────────

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        record = self._store.get(job_id)
        if record is None:
            return None
        return record.to_public()

    def list_jobs(self, limit: int = 20, state: str | None = None) -> dict[str, Any]:
        limit = min(limit, 50)
        jobs = self._store.list_recent(limit=limit, state_filter=state)
        return {"jobs": jobs, "count": len(jobs)}

    # ── Shutdown ──────────────────────────────────────────────────────────────

    def begin_shutdown(self) -> None:
        self._shutting_down = True

    async def drain_queued_jobs(self) -> None:
        """Mark all queued jobs as failed during shutdown."""
        drained: list[JobRecord] = []
        while not self._queue.empty():
            try:
                record = self._queue.get_nowait()
                drained.append(record)
                self._queue.task_done()
            except asyncio.QueueEmpty:
                break

        for record in drained:
            if record.state == "queued":
                record.transition_failed(ERR_SERVICE_SHUTTING_DOWN, get_job_safe_message(ERR_SERVICE_SHUTTING_DOWN))
