"""
Task execution context — Step 23.
Passed to approved task handlers. Provides progress and cancellation.
No auth token. No host. No port. No FastAPI request. No DB.
"""
from __future__ import annotations
import asyncio
from typing import Any

from sovereign_backend.jobs.cancellation import CancellationHandle
from sovereign_backend.jobs.progress import ProgressReporter

__all__ = ["ExecutionContext", "CancelledByRequest"]


class CancelledByRequest(Exception):
    """Raised by checkpoint() when cancellation is requested."""


class ExecutionContext:
    """
    Injected into production task handlers.
    Provides safe progress reporting and cooperative cancellation.
    """

    def __init__(
        self,
        job_id: str,
        task_version: str,
        cancellation: CancellationHandle,
        progress_reporter: ProgressReporter,
        runtime_coordinator: Any = None,
    ) -> None:
        self._job_id = job_id
        self._task_version = task_version
        self._cancellation = cancellation
        self._progress = progress_reporter
        self._runtime_coordinator = runtime_coordinator

    def report_progress(
        self,
        stage: str,
        message: str,
        completed: int | None = None,
        total: int | None = None,
        percentage: float | None = None,
    ) -> None:
        """Report safe progress. Never raises. Truncates long values."""
        self._progress.report(stage, message, completed, total, percentage)

    def is_cancellation_requested(self) -> bool:
        """Return True when the job has been asked to cancel."""
        return self._cancellation.is_requested()

    def checkpoint(self) -> None:
        """
        Raise CancelledByRequest if cancellation is active.
        Handlers should call this between significant units of work.
        """
        if self._cancellation.is_requested():
            raise CancelledByRequest(f"Job {self._job_id} cancelled by request")

    @property
    def job_id(self) -> str:
        return self._job_id

    @property
    def task_version(self) -> str:
        return self._task_version

    @property
    def runtime_coordinator(self) -> Any:
        return self._runtime_coordinator
