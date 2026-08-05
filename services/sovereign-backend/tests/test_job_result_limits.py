"""Tests for result and parameter size limits."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition
from sovereign_backend.jobs.serialization import MAX_RESULT_BYTES, MAX_PARAMETER_BYTES


async def _huge(params):
    return {"data": "x" * 300_000}


@pytest.mark.asyncio
async def test_oversized_result_fails_job():
    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.huge", task_version="1.0",
        display_name="Huge", description="",
        timeout_seconds=5, handler=_huge,
    ))
    mgr = JobManager(registry)
    from sovereign_backend.jobs.worker_pool import WorkerPool
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-huge", "test.huge", "1.0", {})
    for _ in range(30):
        await asyncio.sleep(0.1)
        r = mgr.store.get(snap["job_id"])
        if r and r.is_terminal:
            break
    r = mgr.store.get(snap["job_id"])
    assert r.state == "failed"
    assert r.error["code"] == "job_result_too_large"
    await pool.stop()


def test_parameter_size_limit(job_manager):
    big_params = {"data": "x" * 70_000}
    import pytest
    with pytest.raises(ValueError, match="job_parameters_too_large"):
        job_manager.submit("req-bigparams", "diagnostics.backend-self-check", "1.0", big_params)
