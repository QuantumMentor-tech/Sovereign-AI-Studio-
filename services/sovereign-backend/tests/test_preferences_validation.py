"""Preferences validation tests — Step 26."""
import pytest
from sovereign_backend.preferences.models import (
    PreferencesPatchRequest, validate_route_id, validate_motion_preference,
)


def test_all_motion_values_valid():
    for val in ("system", "reduced", "full"):
        assert validate_motion_preference(val) == val


def test_invalid_motion():
    with pytest.raises(ValueError):
        validate_motion_preference("dark")


def test_valid_routes():
    for route in ("home", "workspaces", "activity", "settings"):
        assert validate_route_id(route) == route


def test_invalid_route():
    with pytest.raises(ValueError):
        validate_route_id("external-page")


def test_route_with_slash_rejected():
    with pytest.raises(ValueError):
        validate_route_id("/home")


def test_route_with_query_rejected():
    with pytest.raises(ValueError):
        validate_route_id("home?q=1")


def test_patch_no_unknown_fields():
    with pytest.raises(Exception):
        PreferencesPatchRequest(
            expected_revision=1,
            database_path="/evil",  # type: ignore[call-arg]
        )


def test_patch_no_theme_field():
    with pytest.raises(Exception):
        PreferencesPatchRequest(expected_revision=1, theme="light")  # type: ignore[call-arg]
