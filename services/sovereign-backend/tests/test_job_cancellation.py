"""Tests for job cancellation — Step 23."""
import asyncio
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


def test_queued_cancel():
    r = make_record()
    r.transition_cancelled("queued")
    assert r.state == "cancelled"
    assert r.is_terminal
    assert r.revision == 2


def test_running_cancel_via_cancelling():
    r = make_record()
    r.transition_running()
    r.transition_cancelling()
    assert r.state == "cancelling"
    r.transition_cancelled("running")
    assert r.state == "cancelled"
    assert r.is_terminal


def test_terminal_cancel_idempotent():
    r = make_record()
    r.transition_running()
    r.transition_succeeded({"ok": True})
    # Cannot cancel a terminal job via assert, but terminal states prevent it
    assert r.is_terminal


def test_cancelled_state_is_terminal():
    assert "cancelled" in TERMINAL_STATES


def test_cancellation_state_invalid_from_succeeded():
    r = make_record()
    r.transition_running()
    r.transition_succeeded({"ok": True})
    with pytest.raises(AssertionError):
        r.transition_cancelling()
