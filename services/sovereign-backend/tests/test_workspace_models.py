"""Workspace model tests — Step 27."""
import pytest
from sovereign_backend.workspaces.models import (
    validate_workspace_name, WORKSPACE_TYPES, WORKSPACE_STATUSES,
    WorkspaceCreateRequest, SELECTION_ID,
)


def test_workspace_types():
    assert "general" in WORKSPACE_TYPES
    assert "development" in WORKSPACE_TYPES
    assert "research" in WORKSPACE_TYPES
    assert "documentation" in WORKSPACE_TYPES
    assert "testing" in WORKSPACE_TYPES


def test_workspace_statuses():
    assert "active" in WORKSPACE_STATUSES
    assert "archived" in WORKSPACE_STATUSES


def test_selection_id():
    assert SELECTION_ID == "local-selection"


def test_workspace_name_required():
    with pytest.raises(ValueError):
        validate_workspace_name("")


def test_workspace_name_max_120():
    with pytest.raises(ValueError):
        validate_workspace_name("x" * 121)


def test_workspace_create_invalid_type():
    with pytest.raises(Exception):
        WorkspaceCreateRequest(name="Test", workspace_type="invalid_type")


def test_workspace_create_no_filesystem():
    fields = WorkspaceCreateRequest.model_fields
    assert "path" not in fields
    assert "directory" not in fields
    assert "git_url" not in fields


def test_workspace_create_no_delete():
    with pytest.raises(Exception):
        WorkspaceCreateRequest(name="Test", delete=True)  # type: ignore[call-arg]
