"""Tests for job models and state transitions."""
import pytest
from sovereign_backend.jobs.models import JobRecord, new_job_id, TERMINAL_STATES


def make_record(**kwargs):
    defaults = dict(
        job_id=new_job_id(),
        client_request_id="req-" + new_job_id(),
        task_type="test.task",
        task_version="1.0",
        parameters={},
        timeout_seconds=10,
    )
    defaults.update(kwargs)
    return JobRecord(**defaults)


def test_initial_state_is_queued():
    r = make_record()
    assert r.state == "queued"
    assert r.revision == 1


def test_transition_running():
    r = make_record()
    r.transition_running()
    assert r.state == "running"
    assert r.revision == 2
    assert r.started_at is not None


def test_transition_succeeded():
    r = make_record()
    r.transition_running()
    r.transition_succeeded({"ok": True})
    assert r.state == "succeeded"
    assert r.revision == 3
    assert r.result == {"ok": True}
    assert r.completed_at is not None


def test_transition_failed():
    r = make_record()
    r.transition_running()
    r.transition_failed("job_execution_failed", "Error")
    assert r.state == "failed"
    assert r.error is not None
    assert r.error["code"] == "job_execution_failed"


def test_transition_timed_out():
    r = make_record()
    r.transition_running()
    r.transition_timed_out()
    assert r.state == "timed-out"
    assert r.error["code"] == "job_timed_out"


def test_terminal_states():
    assert "succeeded" in TERMINAL_STATES
    assert "failed" in TERMINAL_STATES
    assert "timed-out" in TERMINAL_STATES
    assert "queued" not in TERMINAL_STATES
    assert "running" not in TERMINAL_STATES


def test_cannot_succeed_from_queued():
    r = make_record()
    with pytest.raises(AssertionError):
        r.transition_succeeded({})


def test_cannot_run_from_terminal():
    r = make_record()
    r.transition_failed("x", "y")
    with pytest.raises((AssertionError, Exception)):
        r.transition_running()


def test_public_snapshot_excludes_client_request_id():
    r = make_record()
    pub = r.to_public()
    assert "client_request_id" not in pub
    assert "parameters" not in pub
    assert "job_id" in pub
    assert "state" in pub
    assert "revision" in pub


def test_revision_monotonic():
    r = make_record()
    rev0 = r.revision
    r.transition_running()
    assert r.revision > rev0
    r.transition_succeeded({})
    assert r.revision > 2


def test_new_job_id_is_uuid():
    import uuid
    jid = new_job_id()
    uuid.UUID(jid)  # should not raise
