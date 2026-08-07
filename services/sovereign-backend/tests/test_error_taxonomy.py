"""Tests for the cross-layer error taxonomy — Step 24."""
import pytest
from sovereign_backend.observability.error_taxonomy import (
    get_category, is_retryable, CATEGORY_MAP, RETRYABLE_CODES,
)


def test_all_codes_have_category():
    for code in CATEGORY_MAP:
        cat = get_category(code)
        assert cat is not None


def test_unknown_code_returns_internal():
    assert get_category("definitely_unknown_xyz") == "internal"


def test_authentication_failed_category():
    assert get_category("authentication_failed") == "authentication"


def test_validation_failed_category():
    assert get_category("validation_failed") == "validation"


def test_job_not_found_category():
    assert get_category("job_not_found") == "not-found"


def test_job_queue_full_category():
    assert get_category("job_queue_full") == "capacity"


def test_job_cancelled_category():
    assert get_category("job_cancelled") == "cancellation"


def test_internal_error_category():
    assert get_category("internal_error") == "internal"


def test_database_not_configured_category():
    assert get_category("database_not_configured") == "dependency"


def test_retryable_queue_full():
    assert is_retryable("job_queue_full") is True


def test_retryable_timeout():
    assert is_retryable("backend_request_timeout") is True


def test_not_retryable_authentication():
    assert is_retryable("authentication_failed") is False


def test_not_retryable_validation():
    assert is_retryable("validation_failed") is False


def test_not_retryable_not_found():
    assert is_retryable("job_not_found") is False


def test_not_retryable_internal():
    assert is_retryable("internal_error") is False


def test_not_retryable_conflict():
    assert is_retryable("idempotency_conflict") is False


def test_retryable_codes_subset_of_all_codes():
    # All retryable codes must have known categories
    for code in RETRYABLE_CODES:
        cat = get_category(code)
        assert cat != "internal" or code in CATEGORY_MAP, f"{code} retryable but unknown category"
