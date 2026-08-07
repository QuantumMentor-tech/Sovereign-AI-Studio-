"""Tests for event models — Step 23."""
import pytest
from sovereign_backend.events.models import (
    JobEventEnvelope, ProgressPayload, StateChangedPayload,
    BackendSessionId, StreamResetPayload,
)


def test_event_envelope_has_monotonic_id():
    e1 = JobEventEnvelope(event_id=1, event_type="job.created", backend_session_id="s1")
    e2 = JobEventEnvelope(event_id=2, event_type="job.state.changed", backend_session_id="s1")
    assert e2.event_id > e1.event_id


def test_progress_payload_valid():
    p = ProgressPayload(sequence=1, stage="check-1", message="Running", percentage=25.0)
    assert p.percentage == 25.0


def test_progress_payload_percentage_bounds():
    with pytest.raises(Exception):
        ProgressPayload(sequence=1, stage="x", message="y", percentage=101.0)
    with pytest.raises(Exception):
        ProgressPayload(sequence=1, stage="x", message="y", percentage=-1.0)


def test_backend_session_id_reset():
    old = BackendSessionId.get()
    BackendSessionId.reset()
    new = BackendSessionId.get()
    assert new != old


def test_state_changed_payload():
    p = StateChangedPayload(old_state="queued", new_state="running")
    assert p.old_state == "queued"


def test_stream_reset_payload():
    p = StreamResetPayload(reason="session_changed")
    assert p.reason == "session_changed"


def test_envelope_no_sensitive_fields():
    e = JobEventEnvelope(event_id=1, event_type="job.created", backend_session_id="s1", job_id="j1", job_revision=1)
    data = e.model_dump()
    assert "token" not in data
    assert "password" not in data
    assert "host" not in str(data)
