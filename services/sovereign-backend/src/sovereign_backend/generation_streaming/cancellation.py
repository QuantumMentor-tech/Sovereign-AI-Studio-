"""
Thread-safe cancellation context for streaming local generation — Step 36.
Compatible with ExecutionContext.is_cancellation_requested().
"""
from __future__ import annotations
import threading

__all__ = ["GenerationCancellationContext"]


class GenerationCancellationContext:
    def __init__(self, job_id: str) -> None:
        self.job_id = job_id
        self._event = threading.Event()

    def request_cancel(self) -> None:
        self._event.set()

    def is_cancellation_requested(self) -> bool:
        return self._event.is_set()
