"""Tests for the in-memory job store."""
import pytest
from sovereign_backend.jobs.store import JobStore
from sovereign_backend.jobs.models import JobRecord, new_job_id


def make_record(task_type="test.task"):
    return JobRecord(
        job_id=new_job_id(),
        client_request_id="req-" + new_job_id(),
        task_type=task_type,
        task_version="1.0",
        parameters={},
        timeout_seconds=10,
    )


def test_add_and_get():
    store = JobStore()
    r = make_record()
    store.add(r)
    assert store.get(r.job_id) is r


def test_missing_returns_none():
    store = JobStore()
    assert store.get("nonexistent") is None


def test_idempotency_lookup():
    store = JobStore()
    r = make_record()
    store.add(r)
    found = store.lookup_by_request_id(r.client_request_id)
    assert found is r


def test_list_newest_first():
    store = JobStore()
    r1 = make_record()
    r2 = make_record()
    store.add(r1)
    store.add(r2)
    jobs = store.list_recent(limit=10)
    assert jobs[0]["job_id"] == r2.job_id  # newest first


def test_list_state_filter():
    store = JobStore()
    r1 = make_record()
    r2 = make_record()
    r2.transition_running()
    r2.transition_succeeded({"ok": True})
    store.add(r1)
    store.add(r2)
    succeeded = store.list_recent(state_filter="succeeded")
    assert len(succeeded) == 1
    assert succeeded[0]["job_id"] == r2.job_id


def test_eviction_of_terminal_jobs():
    store = JobStore(max_retained=3)
    records = [make_record() for _ in range(4)]
    # Make first 3 terminal, 4th stays queued
    for r in records[:3]:
        r.transition_running()
        r.transition_succeeded({})
        store.add(r)
    store.add(records[3])  # active job
    assert store.size == 3  # oldest terminal evicted


def test_active_jobs_never_evicted():
    store = JobStore(max_retained=2)
    r1 = make_record()
    r2 = make_record()
    store.add(r1)  # queued
    store.add(r2)  # queued — both active, no eviction possible
    # Both remain despite max=2 because no terminal to evict
    assert store.size == 2
