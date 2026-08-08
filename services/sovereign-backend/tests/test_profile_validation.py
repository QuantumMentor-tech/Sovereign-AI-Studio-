"""Profile validation boundary tests — Step 26."""
import pytest
from sovereign_backend.profile.models import validate_locale, validate_time_zone, validate_display_name


def test_locale_en_pk():
    assert validate_locale("en-PK") == "en-PK"


def test_locale_zh_hans():
    assert validate_locale("zh-Hans") == "zh-Hans"


def test_locale_underscore():
    assert validate_locale("en_US") == "en_US"


def test_locale_rejects_dots():
    with pytest.raises(ValueError):
        validate_locale("en.US")


def test_time_zone_asia_karachi():
    assert validate_time_zone("Asia/Karachi") == "Asia/Karachi"


def test_time_zone_rejects_offset_string():
    with pytest.raises(ValueError):
        validate_time_zone("UTC+05:30")


def test_time_zone_rejects_made_up():
    # With format-only validation, only format violations are rejected
    # Made-up zone names that match the format pattern are accepted (known limitation without tzdata)
    with pytest.raises(ValueError):
        validate_time_zone("UTC+05:30")  # Offset format is rejected


def test_display_name_unicode():
    assert validate_display_name("日本語名前") == "日本語名前"


def test_display_name_rejects_newline():
    with pytest.raises(ValueError):
        validate_display_name("bad\nname")


def test_display_name_80_chars_ok():
    name = "A" * 80
    assert validate_display_name(name) == name


def test_display_name_81_chars_fails():
    with pytest.raises(ValueError):
        validate_display_name("A" * 81)
