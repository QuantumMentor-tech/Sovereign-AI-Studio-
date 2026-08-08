"""Workspace selection tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.workspaces.repository import WorkspaceRepository
from sovereign_backend.workspaces.models import SELECTION_ID


@pytest.fixture
async def setup(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "WS", None, "general")
    return pr, wr, p, w


@pytest.mark.asyncio
async def test_default_selection_is_null(setup):
    pr, wr, p, w = setup
    sel = wr.get_selection()
    assert sel.active_project_id is None
    assert sel.active_workspace_id is None
    assert sel.selection_id == SELECTION_ID


@pytest.mark.asyncio
async def test_set_and_get_selection(setup):
    pr, wr, p, w = setup
    sel = wr.set_selection(p.project_id, w.workspace_id, 1)
    assert sel is not None
    sel2 = wr.get_selection()
    assert sel2.active_project_id == p.project_id
    assert sel2.active_workspace_id == w.workspace_id


@pytest.mark.asyncio
async def test_selection_persists_after_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("P", None)
    w = wr.create(p.project_id, "W", None, "general")
    wr.set_selection(p.project_id, w.workspace_id, 1)

    # Simulate restart
    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    wr2 = WorkspaceRepository(cfg.db_path)
    sel = wr2.get_selection()
    assert sel.active_project_id == p.project_id


@pytest.mark.asyncio
async def test_clear_selection_when_workspace_archived(setup):
    pr, wr, p, w = setup
    wr.set_selection(p.project_id, w.workspace_id, 1)
    wr.archive(w.workspace_id, 1)
    wr.clear_selection_for_workspace(w.workspace_id)
    sel = wr.get_selection()
    assert sel.active_workspace_id is None
