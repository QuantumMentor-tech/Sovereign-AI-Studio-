"""
Job manager — Step 23 (rewritten from Step 22).
Owns task registry, job store, queue, and worker pool.
Added: EventBroker integration, cancel_job(), ExecutionContext injection.
"""
from __future__ import annotations
import asyncio
import inspect
import logging
from typing import Any, TYPE_CHECKING

from sovereign_backend.jobs.errors import (
    ERR_TASK_NOT_FOUND, ERR_TASK_DISABLED, ERR_JOB_QUEUE_FULL,
    ERR_IDEMPOTENCY_CONFLICT, ERR_JOB_NOT_FOUND, ERR_JOB_EXECUTION_FAILED,
    ERR_JOB_TIMED_OUT, ERR_JOB_RESULT_TOO_LARGE, ERR_SERVICE_SHUTTING_DOWN,
    ERR_JOB_PARAMETERS_TOO_LARGE, ERR_INTERNAL_JOB_ERROR,
    ERR_JOB_CANCELLED, ERR_CANCELLATION_INVALID_STATE,
    get_job_safe_message,
)
from sovereign_backend.jobs.models import (
    JobRecord, new_job_id, TERMINAL_STATES, CANCELLABLE_STATES,
)
from sovereign_backend.jobs.serialization import check_result_size, check_parameter_size
from sovereign_backend.jobs.store import JobStore
from sovereign_backend.jobs.cancellation import CancellationHandle
from sovereign_backend.jobs.progress import ProgressReporter
from sovereign_backend.jobs.execution_context import ExecutionContext, CancelledByRequest

if TYPE_CHECKING:
    from sovereign_backend.events.broker import EventBroker

logger = logging.getLogger(__name__)
MAX_QUEUE_SIZE = 100
SHUTDOWN_GRACE_SECONDS = 5

__all__ = ["JobManager"]


class JobManager:
    def __init__(
        self,
        registry: Any,
        broker: "EventBroker | None" = None,
        runtime_coordinator: Any = None,
    ) -> None:
        self._registry = registry
        self._store = JobStore()
        self._queue: asyncio.Queue[JobRecord] = asyncio.Queue(maxsize=MAX_QUEUE_SIZE)
        self._shutting_down = False
        self._broker = broker
        self._runtime_coordinator = runtime_coordinator
        # Per-job cancellation handles
        self._cancellation_handles: dict[str, CancellationHandle] = {}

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

        # Create cancellation handle
        handle = CancellationHandle()
        self._cancellation_handles[job_id] = handle

        # Publish created event
        self._publish("job.created", record)

        # Enqueue (should not block since we already checked capacity)
        try:
            self._queue.put_nowait(record)
        except asyncio.QueueFull:
            record.transition_failed(ERR_JOB_QUEUE_FULL, get_job_safe_message(ERR_JOB_QUEUE_FULL))
            self._publish("job.failed", record)
            raise ValueError(ERR_JOB_QUEUE_FULL)

        return record.to_public()

    # ── Cancellation ──────────────────────────────────────────────────────────

    def cancel_job(self, job_id: str) -> dict[str, Any]:
        """Request cancellation of a queued or running job. Returns updated snapshot."""
        record = self._store.get(job_id)
        if record is None:
            raise ValueError(ERR_JOB_NOT_FOUND)

        # Terminal jobs: return current snapshot (idempotent)
        if record.state in TERMINAL_STATES:
            return record.to_public()

        if record.state not in CANCELLABLE_STATES:
            raise ValueError(ERR_CANCELLATION_INVALID_STATE)

        # Signal the cancellation handle
        handle = self._cancellation_handles.get(job_id)
        if handle is not None:
            handle.request()

        # If queued (not yet running), cancel directly
        if record.state == "queued":
            record.transition_cancelled("queued")
            self._publish("job.cancelled", record, {"cancelled_from": "queued"})
            return record.to_public()

        # Running: transition to cancelling
        record.transition_cancelling()
        self._publish("job.state.changed", record, {"old_state": "running", "new_state": "cancelling"})
        return record.to_public()

    # ── Execution ─────────────────────────────────────────────────────────────

    async def execute_job(self, record: JobRecord) -> None:
        """Execute one job. Called by workers. Handles timeout, cancellation, and result validation."""
        if self._shutting_down:
            record.transition_failed(ERR_SERVICE_SHUTTING_DOWN, get_job_safe_message(ERR_SERVICE_SHUTTING_DOWN))
            self._publish("job.failed", record)
            return

        # Check if cancelled while queued
        handle = self._cancellation_handles.get(record.job_id)
        if handle is not None and handle.is_requested():
            record.transition_cancelled()
            self._publish("job.cancelled", record, {"cancelled_from": "queued"})
            return

        task_def = self._registry.resolve(record.task_type, record.task_version)
        if task_def is None:
            record.transition_failed(ERR_TASK_NOT_FOUND, get_job_safe_message(ERR_TASK_NOT_FOUND))
            self._publish("job.failed", record)
            return

        record.transition_running()
        self._publish("job.state.changed", record, {"old_state": "queued", "new_state": "running"})

        if handle is None:
            handle = CancellationHandle()
            self._cancellation_handles[record.job_id] = handle

        # Build progress reporter
        def on_progress(payload: dict[str, Any]) -> None:
            record.update_progress(payload)
            self._publish("job.progress", record, payload)

        progress_reporter = ProgressReporter(job_id=record.job_id, on_progress=on_progress)

        # Build execution context
        ctx = ExecutionContext(
            job_id=record.job_id,
            task_version=record.task_version,
            cancellation=handle,
            progress_reporter=progress_reporter,
            runtime_coordinator=self._runtime_coordinator,
        )

        # Determine if handler accepts ctx
        sig = inspect.signature(task_def.handler)
        params = list(sig.parameters.keys())
        accepts_ctx = len(params) >= 2 or any(
            p.kind in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
            for p in sig.parameters.values()
        )

        try:
            if accepts_ctx:
                coro = task_def.handler(record.parameters, ctx=ctx)
            else:
                coro = task_def.handler(record.parameters)

            # Create the handler task so we can bind it for grace-period cancellation
            handler_task = asyncio.ensure_future(coro)
            handle.bind_task(handler_task)

            result = await asyncio.wait_for(
                handler_task,
                timeout=float(record.timeout_seconds),
            )
        except asyncio.TimeoutError:
            record.transition_timed_out()
            self._publish("job.failed", record)
            return
        except asyncio.CancelledError:
            # Grace period expired — job was cancelled
            if record.state not in TERMINAL_STATES:
                record.transition_cancelled()
                self._publish("job.cancelled", record, {"cancelled_from": "running"})
            raise
        except CancelledByRequest:
            record.transition_cancelled()
            self._publish("job.cancelled", record, {"cancelled_from": "running"})
            return
        except Exception as exc:
            # Check if cancellation was the cause
            if handle.is_requested() and record.state not in TERMINAL_STATES:
                record.transition_cancelled()
                self._publish("job.cancelled", record, {"cancelled_from": "running"})
            else:
                record.transition_failed(ERR_JOB_EXECUTION_FAILED, get_job_safe_message(ERR_JOB_EXECUTION_FAILED))
                self._publish("job.failed", record)
            logger.error('{"event": "job_execution_error", "error_type": "%s"}', type(exc).__name__)
            return

        # Check if cancelled after completion
        if handle.is_requested() and record.state == "running":
            record.transition_cancelled()
            self._publish("job.cancelled", record, {"cancelled_from": "running"})
            return

        # Validate result
        if not isinstance(result, dict):
            record.transition_failed(ERR_JOB_RESULT_TOO_LARGE, get_job_safe_message("job_result_invalid"))
            self._publish("job.failed", record)
            return

        try:
            check_result_size(result)
        except ValueError as e:
            code = str(e)
            record.transition_failed(code, get_job_safe_message(code))
            self._publish("job.failed", record)
            return

        record.transition_succeeded(result)
        self._publish("job.completed", record)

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

    # ── Internal ──────────────────────────────────────────────────────────────

    def _publish(
        self,
        event_type: str,
        record: JobRecord,
        extra_payload: dict[str, Any] | None = None,
    ) -> None:
        """Publish an event to the broker if one is attached."""
        if self._broker is None:
            return
        try:
            from sovereign_backend.events.models import EventType
            self._broker.publish(
                event_type=event_type,  # type: ignore[arg-type]
                job_id=record.job_id,
                job_revision=record.revision,
                payload=extra_payload or {},
            )
        except Exception:
            pass  # Publishing must never break job execution
