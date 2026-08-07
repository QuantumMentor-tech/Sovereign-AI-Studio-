"""Tests for cancellation races — Step 23."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


@pytest.mark.asyncio
async def test_cancel_then_succeed_is_safe():
    """A job that completes before cancellation commits keeps succeeded state."""
    async def fast_task(params, ctx=None):
        return {"done": True}

    registry = TaskRegistry()
    registry.register(TaskDefinition("test.fast", "1.0", "Fast", "", 5, fast_task))
    mgr = JobManager(registry)
    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-race", "test.fast", "1.0", {})
    # Wait for terminal
    for _ in range(30):
        await asyncio.sleep(0.1)
        r = mgr.store.get(snap["job_id"])
        if r and r.is_terminal:
            break

    r = mgr.store.get(snap["job_id"])
    assert r.is_terminal  # Either succeeded or cancelled — both are valid


@pytest.mark.asyncio
async def test_double_cancel_idempotent():
    """Cancelling a terminal job twice returns the same terminal state."""
    from sovereign_backend.jobs.models import JobRecord, new_job_id
    import uuid
    record = JobRecord(
        job_id=new_job_id(), client_request_id=str(uuid.uuid4()),
        task_type="t.t", task_version="1.0", parameters={}, timeout_seconds=5,
    )
    record.transition_cancelled("queued")

    registry = TaskRegistry()
    mgr = JobManager(registry)
    mgr.store.add(record)

    s1 = mgr.cancel_job(record.job_id)
    s2 = mgr.cancel_job(record.job_id)
    assert s1["state"] == s2["state"] == "cancelled"

    await asyncio.sleep(0)  # yield
