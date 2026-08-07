"""
Job cancellation support — Step 23.
Cooperative cancellation context. Grace period. No forced process termination.
"""
from __future__ import annotations
import asyncio
import logging

logger = logging.getLogger(__name__)

CANCELLATION_GRACE_SECONDS: float = 5.0

__all__ = ["CancellationHandle", "CANCELLATION_GRACE_SECONDS"]


class CancellationHandle:
    """
    Per-job cancellation handle.
    Workers check this to honour cooperative cancellation.
    """

    def __init__(self) -> None:
        self._event = asyncio.Event()
        self._running_task: asyncio.Task[None] | None = None

    def request(self) -> None:
        """Signal that cancellation has been requested."""
        self._event.set()

    def is_requested(self) -> bool:
        return self._event.is_set()

    def bind_task(self, task: asyncio.Task[None]) -> None:
        """Bind the running handler task for direct cancellation after grace period."""
        self._running_task = task

    async def wait_grace_then_cancel(self) -> None:
        """
        Wait for CANCELLATION_GRACE_SECONDS for cooperative cleanup.
        Then cancel the bound task if still running.
        """
        await asyncio.sleep(CANCELLATION_GRACE_SECONDS)
        if self._running_task is not None and not self._running_task.done():
            self._running_task.cancel()
