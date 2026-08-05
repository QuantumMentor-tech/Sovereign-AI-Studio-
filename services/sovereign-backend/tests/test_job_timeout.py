"""Tests for job execution timeout."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


async def _slow(params):
    await asyncio.sleep(60)
    return {}


@pytest.mark.asyncio
async def test_job_times_out_and_worker_survives():
    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.slow", task_version="1.0",
        display_name="Slow", description="",
        timeout_seconds=1, handler=_slow,
    ))

    async def _ok(params):
        return {"done": True}

    registry.register(TaskDefinition(
        task_type="test.ok", task_version="1.0",
        display_name="Ok", description="",
        timeout_seconds=5, handler=_ok,
    ))

    mgr = JobManager(registry)
    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-slow", "test.slow", "1.0", {})
    for _ in range(30):
        await asyncio.sleep(0.1)
        r = mgr.store.get(snap["job_id"])
        if r and r.is_terminal:
            break

    r = mgr.store.get(snap["job_id"])
    assert r.state == "timed-out"
    assert r.error["code"] == "job_timed_out"
    # "Traceback" must not appear
    assert "Traceback" not in str(r.error)

    # Worker should still be alive — submit another job
    snap2 = mgr.submit("req-ok", "test.ok", "1.0", {})
    for _ in range(30):
        await asyncio.sleep(0.1)
        r2 = mgr.store.get(snap2["job_id"])
        if r2 and r2.is_terminal:
            break
    r2 = mgr.store.get(snap2["job_id"])
    assert r2.state == "succeeded"

    await pool.stop()
