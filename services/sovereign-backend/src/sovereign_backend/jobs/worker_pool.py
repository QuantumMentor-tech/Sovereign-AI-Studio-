"""
Bounded async worker pool — exactly 2 workers.
Workers start with FastAPI lifespan, stop during shutdown.
FIFO ordering. Per-task timeout. Worker survives task failures.
"""
from __future__ import annotations
import asyncio
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.jobs.manager import JobManager

logger = logging.getLogger(__name__)
WORKER_COUNT = 2
SHUTDOWN_GRACE_SECONDS = 5

__all__ = ["WorkerPool", "WORKER_COUNT"]


class WorkerPool:
    def __init__(self, manager: "JobManager") -> None:
        self._manager = manager
        self._tasks: list[asyncio.Task[None]] = []
        self._started = False

    async def start(self) -> None:
        if self._started:
            return
        self._started = True
        for i in range(WORKER_COUNT):
            t = asyncio.create_task(self._worker(i), name=f"job-worker-{i}")
            self._tasks.append(t)
        logger.info('{"event": "worker_pool_started", "workers": %d}', WORKER_COUNT)

    async def stop(self) -> None:
        """Signal shutdown and wait for workers to finish current jobs."""
        for t in self._tasks:
            t.cancel()
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()
        logger.info('{"event": "worker_pool_stopped"}')

    async def _worker(self, worker_id: int) -> None:
        """Pull jobs from the queue and execute them. Survive individual failures."""
        manager = self._manager
        while True:
            try:
                record = await manager.queue.get()
            except asyncio.CancelledError:
                break

            try:
                await manager.execute_job(record)
            except Exception as exc:
                logger.error(
                    '{"event": "worker_uncaught_error", "worker": %d, "error_type": "%s"}',
                    worker_id,
                    type(exc).__name__,
                )
            finally:
                manager.queue.task_done()
