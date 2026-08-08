"""Restart persistence tests for projects and workspaces — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.workspaces.repository import WorkspaceRepository


@pytest.mark.asyncio
async def test_projects_survive_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    p = pr.create("Persistent Project", "Some description")

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    pr2 = ProjectRepository(cfg.db_path)
    p2 = pr2.get(p.project_id)
    assert p2 is not None
    assert p2.name == "Persistent Project"


@pytest.mark.asyncio
async def test_workspaces_survive_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "Persistent WS", None, "research")

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    wr2 = WorkspaceRepository(cfg.db_path)
    w2 = wr2.get(w.workspace_id)
    assert w2 is not None
    assert w2.name == "Persistent WS"
    assert w2.workspace_type == "research"


@pytest.mark.asyncio
async def test_selection_survives_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "WS", None, "general")
    wr.set_selection(p.project_id, w.workspace_id, 1)

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    wr2 = WorkspaceRepository(cfg.db_path)
    sel = wr2.get_selection()
    assert sel.active_project_id == p.project_id
    assert sel.active_workspace_id == w.workspace_id
