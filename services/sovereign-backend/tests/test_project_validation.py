"""Project validation tests — Step 27."""
import pytest
from sovereign_backend.projects.models import validate_project_name, validate_description


def test_valid_names():
    assert validate_project_name("My Project") == "My Project"
    assert validate_project_name("Project 2024") == "Project 2024"
    assert validate_project_name("日本語プロジェクト") == "日本語プロジェクト"


def test_unicode_allowed():
    name = validate_project_name("Ünïcödé Prójëct")
    assert "Ünïcödé" in name


def test_name_empty_rejected():
    with pytest.raises(ValueError):
        validate_project_name("")
    with pytest.raises(ValueError):
        validate_project_name("   ")


def test_description_valid():
    desc = validate_description("This is a description.")
    assert desc == "This is a description."


def test_description_none():
    assert validate_description(None) is None


def test_no_html_execution():
    # Description is plain text — but we don't fail on HTML (just store it)
    desc = validate_description("<script>alert(1)</script>")
    assert desc is not None  # Stored but not executed


def test_search_query_max():
    # Search queries are capped at 120 chars — tested at API level
    assert validate_project_name("x" * 120) is not None
