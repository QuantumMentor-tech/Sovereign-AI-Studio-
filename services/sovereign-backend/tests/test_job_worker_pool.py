"""Tests for the worker pool — concurrency and FIFO."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.jobs.worker_pool import WorkerPool, WORKER_COUNT
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


def test_worker_count():
    assert WORKER_COUNT == 2


@pytest.mark.asyncio
async def test_production_task_runs_end_to_end():
    """Worker pool executes the production diagnostic task."""
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    mgr = JobManager(registry)
    pool = WorkerPool(mgr)
    await pool.start()

    snap = mgr.submit("req-wp-1", "diagnostics.backend-self-check", "1.0", {})
    job_id = snap["job_id"]
    record = mgr.store.get(job_id)

    # Wait for completion
    for _ in range(50):
        await asyncio.sleep(0.1)
        if record and record.is_terminal:
            break

    assert record.state == "succeeded"
    await pool.stop()


@pytest.mark.asyncio
async def test_worker_survives_task_failure():
    """Worker continues after one task fails."""
    gate = asyncio.Event()

    async def fail_task(params):
        raise RuntimeError("Deliberate test failure")

    async def success_task(params):
        return {"ok": True}

    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.fail", task_version="1.0",
        display_name="Fail", description="",
        timeout_seconds=5, handler=fail_task,
    ))
    registry.register(TaskDefinition(
        task_type="test.ok", task_version="1.0",
        display_name="Ok", description="",
        timeout_seconds=5, handler=success_task,
    ))

    mgr = JobManager(registry)
    pool = WorkerPool(mgr)
    await pool.start()

    mgr.submit("req-fail", "test.fail", "1.0", {})
    snap2 = mgr.submit("req-ok", "test.ok", "1.0", {})

    for _ in range(50):
        await asyncio.sleep(0.1)
        r2 = mgr.store.get(snap2["job_id"])
        if r2 and r2.is_terminal:
            break

    r2 = mgr.store.get(snap2["job_id"])
    assert r2.state == "succeeded"
    await pool.stop()


@pytest.mark.asyncio
async def test_max_concurrent_is_two():
    """At most 2 jobs run simultaneously."""
    running = []
    running_max = [0]
    gate = asyncio.Event()

    async def blocking_task(params):
        running.append(1)
        running_max[0] = max(running_max[0], len(running))
        await gate.wait()
        running.pop()
        return {"done": True}

    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.block", task_version="1.0",
        display_name="Block", description="",
        timeout_seconds=30, handler=blocking_task,
    ))

    mgr = JobManager(registry)
    pool = WorkerPool(mgr)
    await pool.start()

    for i in range(4):
        mgr.submit(f"req-b{i}", "test.block", "1.0", {})

    # Wait a bit for workers to pick up
    await asyncio.sleep(0.3)
    assert running_max[0] <= WORKER_COUNT

    gate.set()
    await asyncio.sleep(0.3)
    await pool.stop()
