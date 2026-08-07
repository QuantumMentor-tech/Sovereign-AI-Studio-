"""Queue health threshold tests — Step 24."""
import pytest
from sovereign_backend.health.checks import _check_job_queue, _QUEUE_DEGRADED_PCT, _QUEUE_UNHEALTHY_PCT


def test_degraded_threshold_is_70():
    assert _QUEUE_DEGRADED_PCT == 70.0


def test_unhealthy_threshold_is_90():
    assert _QUEUE_UNHEALTHY_PCT == 90.0


def test_empty_queue_is_healthy(test_app):
    comp, queued, cap, pct = _check_job_queue(test_app)
    assert comp.status == "healthy"
    assert queued == 0
    assert cap == 100


def test_below_70_pct_is_healthy(monkeypatch, test_app):
    mgr = test_app.state.job_manager
    monkeypatch.setattr(mgr.queue, "qsize", lambda: 50)
    comp, queued, cap, pct = _check_job_queue(test_app)
    assert comp.status == "healthy"
    assert pct == 50.0


def test_70_pct_is_degraded(monkeypatch, test_app):
    mgr = test_app.state.job_manager
    monkeypatch.setattr(mgr.queue, "qsize", lambda: 70)
    comp, queued, cap, pct = _check_job_queue(test_app)
    assert comp.status == "degraded"


def test_90_pct_is_unhealthy(monkeypatch, test_app):
    mgr = test_app.state.job_manager
    monkeypatch.setattr(mgr.queue, "qsize", lambda: 90)
    comp, queued, cap, pct = _check_job_queue(test_app)
    assert comp.status == "unhealthy"


def test_full_queue_is_unhealthy(monkeypatch, test_app):
    mgr = test_app.state.job_manager
    monkeypatch.setattr(mgr.queue, "qsize", lambda: 100)
    comp, _, _, pct = _check_job_queue(test_app)
    assert comp.status == "unhealthy"
    assert pct == 100.0


def test_no_job_manager_is_unhealthy(test_app, monkeypatch):
    monkeypatch.setattr(test_app.state, "job_manager", None)
    comp, _, _, _ = _check_job_queue(test_app)
    assert comp.status == "unhealthy"
