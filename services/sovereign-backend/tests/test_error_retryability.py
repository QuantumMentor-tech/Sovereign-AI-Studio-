"""Tests for error retryability in the error envelope — Step 24."""
import pytest
from sovereign_backend.errors.models import make_error_envelope


def test_queue_full_is_retryable():
    env = make_error_envelope("job_queue_full", "Queue full")
    assert env.error.retryable is True


def test_timeout_is_retryable():
    env = make_error_envelope("backend_request_timeout", "Timeout")
    assert env.error.retryable is True


def test_auth_not_retryable():
    env = make_error_envelope("authentication_failed", "Auth failed")
    assert env.error.retryable is False


def test_validation_not_retryable():
    env = make_error_envelope("validation_failed", "Bad request")
    assert env.error.retryable is False


def test_not_found_not_retryable():
    env = make_error_envelope("job_not_found", "Not found")
    assert env.error.retryable is False


def test_internal_not_retryable():
    env = make_error_envelope("internal_error", "Internal error")
    assert env.error.retryable is False


def test_envelope_has_category():
    env = make_error_envelope("job_queue_full", "Queue full")
    assert env.error.category == "capacity"


def test_envelope_carries_correlation_id():
    env = make_error_envelope(
        "job_not_found", "Not found",
        correlation_id="00000000-0000-4000-8000-000000000001",
    )
    assert env.error.correlation_id == "00000000-0000-4000-8000-000000000001"


def test_envelope_carries_request_id():
    env = make_error_envelope("validation_failed", "Bad", request_id="req-1")
    assert env.error.request_id == "req-1"


def test_service_not_ready_is_retryable():
    env = make_error_envelope("service_not_ready", "Not ready")
    assert env.error.retryable is True
