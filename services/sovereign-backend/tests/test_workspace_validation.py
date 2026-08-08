"""Workspace validation tests — Step 27."""
import pytest
from sovereign_backend.workspaces.models import (
    validate_workspace_name, WorkspaceCreateRequest, WORKSPACE_TYPES,
)


def test_all_types_valid():
    for t in WORKSPACE_TYPES:
        req = WorkspaceCreateRequest(name="Test", workspace_type=t)
        assert req.workspace_type == t


def test_invalid_type_rejected():
    with pytest.raises(Exception):
        WorkspaceCreateRequest(name="Test", workspace_type="code_execution")


def test_name_max_120():
    assert validate_workspace_name("x" * 120) == "x" * 120
    with pytest.raises(ValueError):
        validate_workspace_name("x" * 121)


def test_no_filesystem_path_in_request():
    fields = WorkspaceCreateRequest.model_fields
    assert "path" not in fields
    assert "directory" not in fields
    assert "command" not in fields


def test_no_git_field():
    fields = WorkspaceCreateRequest.model_fields
    assert "git_url" not in fields
    assert "git_branch" not in fields
