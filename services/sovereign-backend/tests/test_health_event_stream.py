"""Event stream health checks — Step 24."""
import pytest
from sovereign_backend.health.checks import _check_event_broker, _check_event_streaming


def test_event_broker_healthy_when_present(test_app):
    comp, hist, cap, subs = _check_event_broker(test_app)
    assert comp.status == "healthy"


def test_event_broker_unhealthy_when_missing(test_app, monkeypatch):
    monkeypatch.setattr(test_app.state, "event_broker", None)
    comp, _, _, _ = _check_event_broker(test_app)
    assert comp.status == "unhealthy"


def test_event_streaming_reports_heartbeat_state(test_app):
    comp = _check_event_streaming(test_app)
    # Heartbeat task not started in tests — degraded is acceptable
    assert comp.status in ("healthy", "degraded")


def test_event_streaming_unhealthy_without_broker(test_app, monkeypatch):
    monkeypatch.setattr(test_app.state, "event_broker", None)
    comp = _check_event_streaming(test_app)
    assert comp.status == "unhealthy"


def test_event_history_metrics(test_app):
    broker = test_app.state.event_broker
    # Publish a test event
    broker.publish("job.created", job_id="test-id", job_revision=1)
    _, hist_count, hist_cap, subs = _check_event_broker(test_app)
    assert hist_count >= 1
    assert hist_cap == 1000
