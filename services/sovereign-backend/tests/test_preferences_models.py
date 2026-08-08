"""Preferences model tests — Step 26."""
import pytest
from sovereign_backend.preferences.models import (
    validate_motion_preference, validate_route_id,
    PreferencesPatchRequest, PREFERENCES_ID, APPROVED_MOTION_VALUES, APPROVED_ROUTE_IDS,
)


def test_approved_motion_values():
    assert "system" in APPROVED_MOTION_VALUES
    assert "reduced" in APPROVED_MOTION_VALUES
    assert "full" in APPROVED_MOTION_VALUES


def test_approved_route_ids():
    assert "home" in APPROVED_ROUTE_IDS
    assert "activity" in APPROVED_ROUTE_IDS
    assert "settings" in APPROVED_ROUTE_IDS


def test_validate_motion_valid():
    assert validate_motion_preference("system") == "system"
    assert validate_motion_preference("reduced") == "reduced"
    assert validate_motion_preference("full") == "full"


def test_validate_motion_invalid():
    with pytest.raises(ValueError):
        validate_motion_preference("light")


def test_validate_route_valid():
    assert validate_route_id("home") == "home"
    assert validate_route_id("activity") == "activity"


def test_validate_route_none():
    assert validate_route_id(None) is None


def test_validate_route_invalid():
    with pytest.raises(ValueError, match="known route"):
        validate_route_id("unknown-page")


def test_validate_route_rejects_slash():
    with pytest.raises(ValueError, match="slashes"):
        validate_route_id("/home")


def test_patch_request_extra_fields_rejected():
    with pytest.raises(Exception):
        PreferencesPatchRequest(expected_revision=1, theme="light")  # type: ignore[call-arg]


def test_preferences_id_value():
    assert PREFERENCES_ID == "local-preferences"
