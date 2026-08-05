"""Tests for the job manager."""
import asyncio
import pytest
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.tasks.definitions import TaskDefinition


async def _success(params):
    return {"done": True}


async def _failure(params):
    raise RuntimeError("Intentional test failure")


async def _huge_result(params):
    return {"data": "x" * 300_000}


async def _timeout_task(params):
    await asyncio.sleep(60)
    return {}


def make_manager(handlers=None):
    registry = TaskRegistry()
    registry.register(TaskDefinition(
        task_type="test.success", task_version="1.0",
        display_name="Success", description="",
        timeout_seconds=5, handler=_success,
    ))
    registry.register(TaskDefinition(
        task_type="test.failure", task_version="1.0",
        display_name="Failure", description="",
        timeout_seconds=5, handler=_failure,
    ))
    registry.register(TaskDefinition(
        task_type="test.huge", task_version="1.0",
        display_name="Huge", description="",
        timeout_seconds=5, handler=_huge_result,
    ))
    registry.register(TaskDefinition(
        task_type="test.timeout", task_version="1.0",
        display_name="Timeout", description="",
        timeout_seconds=1, handler=_timeout_task,
    ))
    return JobManager(registry)


def test_submit_valid_job():
    mgr = make_manager()
    snap = mgr.submit("req-1", "test.success", "1.0", {})
    assert snap["state"] == "queued"
    assert snap["revision"] == 1


def test_submit_unknown_task():
    mgr = make_manager()
    with pytest.raises(ValueError, match="task_not_found"):
        mgr.submit("req-2", "missing.task", "1.0", {})


def test_idempotent_resubmission():
    mgr = make_manager()
    snap1 = mgr.submit("req-3", "test.success", "1.0", {})
    snap2 = mgr.submit("req-3", "test.success", "1.0", {})
    assert snap1["job_id"] == snap2["job_id"]


def test_idempotency_conflict():
    mgr = make_manager()
    mgr.submit("req-4", "test.success", "1.0", {})
    with pytest.raises(ValueError, match="idempotency_conflict"):
        mgr.submit("req-4", "test.failure", "1.0", {})


def test_queue_full():
    from unittest.mock import patch
    mgr = make_manager()
    with patch.object(mgr._queue, 'full', return_value=True):
        with pytest.raises(ValueError, match="job_queue_full"):
            mgr.submit("req-5", "test.success", "1.0", {})


@pytest.mark.asyncio
async def test_execute_success():
    mgr = make_manager()
    snap = mgr.submit("req-6", "test.success", "1.0", {})
    record = mgr.store.get(snap["job_id"])
    await mgr.execute_job(record)
    assert record.state == "succeeded"
    assert record.result == {"done": True}


@pytest.mark.asyncio
async def test_execute_failure_safe():
    mgr = make_manager()
    snap = mgr.submit("req-7", "test.failure", "1.0", {})
    record = mgr.store.get(snap["job_id"])
    await mgr.execute_job(record)
    assert record.state == "failed"
    assert record.error["code"] == "job_execution_failed"


@pytest.mark.asyncio
async def test_execute_timeout():
    mgr = make_manager()
    snap = mgr.submit("req-8", "test.timeout", "1.0", {})
    record = mgr.store.get(snap["job_id"])
    await mgr.execute_job(record)
    assert record.state == "timed-out"
    assert record.error["code"] == "job_timed_out"


@pytest.mark.asyncio
async def test_execute_result_too_large():
    mgr = make_manager()
    snap = mgr.submit("req-9", "test.huge", "1.0", {})
    record = mgr.store.get(snap["job_id"])
    await mgr.execute_job(record)
    assert record.state == "failed"
    assert record.error["code"] == "job_result_too_large"


def test_get_job():
    mgr = make_manager()
    snap = mgr.submit("req-10", "test.success", "1.0", {})
    got = mgr.get_job(snap["job_id"])
    assert got is not None
    assert got["job_id"] == snap["job_id"]


def test_list_jobs_newest_first():
    mgr = make_manager()
    s1 = mgr.submit("req-11", "test.success", "1.0", {})
    s2 = mgr.submit("req-12", "test.success", "1.0", {})
    result = mgr.list_jobs()
    jobs = result["jobs"]
    assert jobs[0]["job_id"] == s2["job_id"]  # newest first


def test_shutdown_rejects_new_submissions():
    mgr = make_manager()
    mgr.begin_shutdown()
    with pytest.raises(ValueError, match="service_shutting_down"):
        mgr.submit("req-13", "test.success", "1.0", {})
