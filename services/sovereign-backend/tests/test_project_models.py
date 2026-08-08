"""Project model validation tests — Step 27."""
import pytest
from sovereign_backend.projects.models import (
    validate_project_name, validate_description,
    ProjectCreateRequest, ProjectUpdateRequest,
)


def test_name_required():
    with pytest.raises(ValueError):
        validate_project_name("")
    with pytest.raises(ValueError):
        validate_project_name("   ")


def test_name_trimmed():
    assert validate_project_name("  My Project  ") == "My Project"


def test_name_max_120():
    assert validate_project_name("x" * 120) == "x" * 120
    with pytest.raises(ValueError, match="120"):
        validate_project_name("x" * 121)


def test_name_no_control():
    with pytest.raises(ValueError):
        validate_project_name("bad\x00name")


def test_name_no_newline():
    with pytest.raises(ValueError):
        validate_project_name("bad\nname")


def test_description_optional():
    assert validate_description(None) is None
    assert validate_description("   ") is None


def test_description_max_2000():
    assert validate_description("x" * 2000) == "x" * 2000
    with pytest.raises(ValueError, match="2000"):
        validate_description("x" * 2001)


def test_create_request_extra_rejected():
    with pytest.raises(Exception):
        ProjectCreateRequest(name="Test", delete=True)  # type: ignore[call-arg]


def test_update_request_requires_revision():
    with pytest.raises(Exception):
        ProjectUpdateRequest(name="New")


def test_no_delete_field():
    fields = ProjectCreateRequest.model_fields
    assert "delete" not in fields
    assert "project_path" not in fields
