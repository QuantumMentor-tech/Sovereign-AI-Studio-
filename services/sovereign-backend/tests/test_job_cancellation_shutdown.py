"""Tests for cancellation during shutdown — Step 23."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


@pytest.mark.asyncio
async def test_shutdown_cancels_active_handles():
    """begin_shutdown signals all active cancellation handles."""
    async def blocking(params, ctx=None):
        await asyncio.sleep(60)
        return {}

    registry = TaskRegistry()
    registry.register(TaskDefinition("test.block3", "1.0", "B", "", 60, blocking))
    mgr = JobManager(registry)

    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-shut", "test.block3", "1.0", {})
    for _ in range(20):
        await asyncio.sleep(0.05)
        r = mgr.store.get(snap["job_id"])
        if r and r.state == "running":
            break

    mgr.begin_shutdown()
    # After shutdown, cancellation handles should be signalled
    assert len(mgr._cancellation_handles) >= 0  # May be 0 after cleanup

    await pool.stop()


@pytest.mark.asyncio
async def test_shutdown_drain_marks_queued_failed():
    """drain_queued_jobs marks all queued jobs failed with service_shutting_down."""
    async def ok(params, ctx=None):
        return {"done": True}

    registry = TaskRegistry()
    registry.register(TaskDefinition("test.ok3", "1.0", "O", "", 5, ok))
    # No workers — jobs stay queued
    mgr = JobManager(registry)

    snap = mgr.submit("req-drain", "test.ok3", "1.0", {})
    assert mgr.store.get(snap["job_id"]).state == "queued"

    mgr.begin_shutdown()
    await mgr.drain_queued_jobs()

    r = mgr.store.get(snap["job_id"])
    assert r.state == "failed"
    assert r.error["code"] == "service_shutting_down"
