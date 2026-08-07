"""Tests for cancellation of running jobs — Step 23."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.jobs.execution_context import ExecutionContext, CancelledByRequest


@pytest.mark.asyncio
async def test_cancel_running_job():
    """Cancel a running job via cooperative context."""
    gate = asyncio.Event()

    async def blocking_task(params, ctx: ExecutionContext | None = None):
        while True:
            await asyncio.sleep(0.05)
            if ctx and ctx.is_cancellation_requested():
                raise CancelledByRequest("cancelled")

    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.block", task_version="1.0",
        display_name="Block", description="",
        timeout_seconds=30, handler=blocking_task,
    ))

    mgr = JobManager(registry)
    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-c1", "test.block", "1.0", {})
    job_id = snap["job_id"]

    # Wait for running
    for _ in range(20):
        await asyncio.sleep(0.05)
        r = mgr.store.get(job_id)
        if r and r.state == "running":
            break

    # Request cancellation
    mgr.cancel_job(job_id)

    # Wait for cancelled
    for _ in range(50):
        await asyncio.sleep(0.1)
        r = mgr.store.get(job_id)
        if r and r.is_terminal:
            break

    r = mgr.store.get(job_id)
    assert r.state == "cancelled"

    await pool.stop()


@pytest.mark.asyncio
async def test_worker_survives_after_cancellation():
    """Worker continues accepting jobs after one cancellation."""
    async def ok_task(params, ctx=None):
        return {"done": True}

    async def blocking_task(params, ctx=None):
        for _ in range(100):
            await asyncio.sleep(0.05)
            if ctx and ctx.is_cancellation_requested():
                raise CancelledByRequest("cancelled")
        return {}

    registry = TaskRegistry()
    registry.register(TaskDefinition("test.block2", "1.0", "B", "", 30, blocking_task))
    registry.register(TaskDefinition("test.ok2", "1.0", "O", "", 5, ok_task))

    mgr = JobManager(registry)
    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-block2", "test.block2", "1.0", {})
    for _ in range(20):
        await asyncio.sleep(0.05)
        r = mgr.store.get(snap["job_id"])
        if r and r.state == "running":
            break
    mgr.cancel_job(snap["job_id"])
    for _ in range(40):
        await asyncio.sleep(0.1)
        r = mgr.store.get(snap["job_id"])
        if r and r.is_terminal:
            break

    # Worker should still execute new jobs
    snap2 = mgr.submit("req-ok2", "test.ok2", "1.0", {})
    for _ in range(30):
        await asyncio.sleep(0.1)
        r2 = mgr.store.get(snap2["job_id"])
        if r2 and r2.is_terminal:
            break

    r2 = mgr.store.get(snap2["job_id"])
    assert r2.state == "succeeded"
    await pool.stop()
