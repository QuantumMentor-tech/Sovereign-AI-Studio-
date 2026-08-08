"""Profile model validation tests — Step 26."""
import pytest
from sovereign_backend.profile.models import (
    validate_display_name, validate_preferred_name,
    validate_locale, validate_time_zone, ProfileUpdateRequest, PROFILE_ID,
)


def test_display_name_optional():
    assert validate_display_name(None) is None


def test_display_name_trimmed():
    assert validate_display_name("  Alice  ") == "Alice"


def test_display_name_empty_becomes_none():
    assert validate_display_name("   ") is None


def test_display_name_max_80():
    with pytest.raises(ValueError, match="80"):
        validate_display_name("x" * 81)


def test_display_name_no_control():
    with pytest.raises(ValueError):
        validate_display_name("name\x00bad")


def test_preferred_name_max_50():
    with pytest.raises(ValueError, match="50"):
        validate_preferred_name("x" * 51)


def test_locale_valid():
    assert validate_locale("en") == "en"
    assert validate_locale("en-US") == "en-US"
    assert validate_locale("zh-Hans") == "zh-Hans"


def test_locale_rejects_path():
    with pytest.raises(ValueError, match="path"):
        validate_locale("en/US")


def test_locale_max_35():
    with pytest.raises(ValueError, match="35"):
        validate_locale("x" * 36)


def test_locale_invalid_pattern():
    with pytest.raises(ValueError, match="BCP 47"):
        validate_locale("123-invalid")


def test_time_zone_valid():
    assert validate_time_zone("UTC") == "UTC"
    assert validate_time_zone("Asia/Karachi") == "Asia/Karachi"


def test_time_zone_invalid():
    with pytest.raises(ValueError, match="IANA"):
        validate_time_zone("Not/A/Timezone/XYZ")


def test_time_zone_max_100():
    with pytest.raises(ValueError, match="100"):
        validate_time_zone("A" * 101)


def test_profile_update_extra_fields_rejected():
    with pytest.raises(Exception):
        ProfileUpdateRequest(
            locale="en", time_zone="UTC", expected_revision=1,
            secret="hack"  # type: ignore[call-arg]
        )


def test_profile_id_is_local_user():
    assert PROFILE_ID == "local-user"
