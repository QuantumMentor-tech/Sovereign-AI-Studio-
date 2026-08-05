"""Tests for service lifecycle state transitions."""
import pytest
from sovereign_backend.state import ServiceState


def test_initial_status_is_starting():
    state = ServiceState()
    assert state.status == "starting"
    assert state.is_ready is False


def test_mark_ready():
    state = ServiceState()
    state.mark_ready("127.0.0.1", 8080)
    assert state.status == "ready"
    assert state.is_ready is True
    assert state.bound_host == "127.0.0.1"
    assert state.bound_port == 8080


def test_mark_stopping():
    state = ServiceState()
    state.mark_ready("127.0.0.1", 8080)
    state.mark_stopping()
    assert state.status == "stopping"
    assert state.is_ready is False
    assert state.is_shutting_down is True


def test_mark_stopped():
    state = ServiceState()
    state.mark_ready("127.0.0.1", 8080)
    state.mark_stopping()
    state.mark_stopped()
    assert state.status == "stopped"
    assert state.is_ready is False
    assert state.is_shutting_down is False


def test_mark_failed():
    state = ServiceState()
    state.mark_failed()
    assert state.status == "failed"
    assert state.is_ready is False


def test_readiness_false_during_shutdown():
    state = ServiceState()
    state.mark_ready("127.0.0.1", 8080)
    state.mark_stopping()
    assert state.is_ready is False


def test_separate_state_per_app_instance():
    from pydantic import SecretStr
    from sovereign_backend.config import BackendSettings
    from sovereign_backend.app import create_app

    settings = BackendSettings(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
    app1 = create_app(settings)
    app2 = create_app(settings)
    assert app1.state.service_state is not app2.state.service_state


def test_no_database_initialization():
    state = ServiceState()
    assert not hasattr(state, "db")
    assert not hasattr(state, "database")


def test_no_model_initialization():
    state = ServiceState()
    assert not hasattr(state, "model")
    assert not hasattr(state, "models")


def test_no_background_worker():
    state = ServiceState()
    assert not hasattr(state, "workers")
    assert not hasattr(state, "scheduler")
