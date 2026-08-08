"""Workspace service tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.service import ProjectService
from sovereign_backend.workspaces.service import WorkspaceService
from sovereign_backend.workspaces.models import (
    WorkspaceCreateRequest, WorkspaceUpdateRequest, SelectionUpdateRequest,
)
from sovereign_backend.projects.models import ProjectCreateRequest


@pytest.fixture
async def services(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    ps = ProjectService(cfg.db_path)
    ws = WorkspaceService(cfg.db_path)
    p, _ = await ps.create_project(ProjectCreateRequest(name="Test Project"))
    return ps, ws, p


@pytest.mark.asyncio
async def test_create_workspace(services):
    ps, ws, p = services
    req = WorkspaceCreateRequest(name="Main WS")
    response, err = await ws.create_workspace(p.project_id, req)
    assert err is None
    assert response.name == "Main WS"


@pytest.mark.asyncio
async def test_workspace_name_conflict(services):
    ps, ws, p = services
    req = WorkspaceCreateRequest(name="Dup WS")
    await ws.create_workspace(p.project_id, req)
    _, err = await ws.create_workspace(p.project_id, req)
    assert err == "workspace_name_conflict"


@pytest.mark.asyncio
async def test_get_selection(services):
    ps, ws, p = services
    sel = await ws.get_selection()
    assert sel.active_project_id is None


@pytest.mark.asyncio
async def test_set_selection(services):
    ps, ws, p = services
    w_resp, _ = await ws.create_workspace(p.project_id, WorkspaceCreateRequest(name="WS"))
    sel = await ws.get_selection()
    req = SelectionUpdateRequest(
        active_project_id=p.project_id,
        active_workspace_id=w_resp.workspace_id,
        expected_revision=sel.revision,
    )
    sel2, conflict = await ws.set_selection(req)
    assert conflict is False
    assert sel2.active_project_id == p.project_id
