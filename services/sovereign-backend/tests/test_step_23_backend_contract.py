"""Step 23 backend contract verification."""
import pytest
from sovereign_backend.jobs.models import TERMINAL_STATES, ACTIVE_STATES


def test_cancelled_is_terminal():
    assert "cancelled" in TERMINAL_STATES


def test_cancelling_is_active():
    assert "cancelling" in ACTIVE_STATES


def test_new_states_complete():
    all_states = TERMINAL_STATES | ACTIVE_STATES
    expected = {"queued", "running", "cancelling", "cancelled", "succeeded", "failed", "timed-out"}
    assert expected == all_states


def test_cancel_endpoint_registered(client, auth_header):
    import uuid
    fake = str(uuid.uuid4())
    resp = client.post(f"/api/v1/jobs/{fake}/cancel", headers=auth_header)
    assert resp.status_code in (404, 409)  # Not 405 Method Not Allowed


def test_events_endpoint_registered(client, auth_header):
    # Should return 200 (starts streaming) not 404
    # We can't easily test SSE in TestClient, but we can check auth
    resp = client.get("/api/v1/jobs/events")
    assert resp.status_code == 401  # Protected, not 404


def test_event_broker_exists_in_app(test_app):
    assert test_app.state.event_broker is not None


def test_event_has_session_id(test_app):
    broker = test_app.state.event_broker
    assert broker.session_id is not None
    assert len(broker.session_id) > 0


def test_no_external_network_in_events():
    import pathlib
    import re
    events_src = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "events"
    for f in events_src.rglob("*.py"):
        src = f.read_text()
        assert not re.search(r"https?://(?!127\.0\.0\.1)", src), f"{f.name} has external URL"
