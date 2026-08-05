"""Tests for graceful shutdown behavior."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


async def _ok(params):
    return {"done": True}


@pytest.mark.asyncio
async def test_shutdown_rejects_new_jobs():
    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.ok", task_version="1.0",
        display_name="Ok", description="", timeout_seconds=5, handler=_ok,
    ))
    mgr = JobManager(registry)
    mgr.begin_shutdown()
    with pytest.raises(ValueError, match="service_shutting_down"):
        mgr.submit("req-s1", "test.ok", "1.0", {})


@pytest.mark.asyncio
async def test_queued_jobs_drained_on_shutdown():
    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.ok", task_version="1.0",
        display_name="Ok", description="", timeout_seconds=5, handler=_ok,
    ))
    # No workers — jobs stay queued
    mgr = JobManager(registry)
    snap = mgr.submit("req-s2", "test.ok", "1.0", {})
    assert mgr.store.get(snap["job_id"]).state == "queued"

    mgr.begin_shutdown()
    await mgr.drain_queued_jobs()

    record = mgr.store.get(snap["job_id"])
    assert record.state == "failed"
    assert record.error["code"] == "service_shutting_down"
