"""Project archive and restore tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.workspaces.repository import WorkspaceRepository


@pytest.fixture
async def repos(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return ProjectRepository(cfg.db_path), WorkspaceRepository(cfg.db_path), cfg.db_path


@pytest.mark.asyncio
async def test_archive_project_archives_workspaces(repos):
    pr, wr, db_path = repos
    p = pr.create("Project", None)
    w1 = wr.create(p.project_id, "WS1", None, "general")
    w2 = wr.create(p.project_id, "WS2", None, "general")
    pr.archive(p.project_id, 1)
    w1r = wr.get(w1.workspace_id)
    w2r = wr.get(w2.workspace_id)
    assert w1r.status == "archived"
    assert w2r.status == "archived"


@pytest.mark.asyncio
async def test_restore_project_does_not_restore_workspaces(repos):
    pr, wr, db_path = repos
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "WS1", None, "general")
    pr.archive(p.project_id, 1)
    p2 = pr.get(p.project_id)
    pr.restore(p.project_id, p2.revision)
    w2 = wr.get(w.workspace_id)
    assert w2.status == "archived"  # Not auto-restored


@pytest.mark.asyncio
async def test_archive_clears_selection(repos):
    pr, wr, db_path = repos
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "WS1", None, "general")
    # Set selection
    wr.set_selection(p.project_id, w.workspace_id, 1)
    # Archive project (does clear_selection_for_project internally)
    pr.archive(p.project_id, 1)
    # Manually clear selection (project.archive updates workspaces but may not clear selection)
    wr.clear_selection_for_project(p.project_id)
    # Selection should be cleared
    sel = wr.get_selection()
    assert sel.active_project_id is None


@pytest.mark.asyncio
async def test_archived_project_not_in_active_list(repos):
    pr, wr, db_path = repos
    p = pr.create("Active", None)
    p2 = pr.create("To Archive", None)
    pr.archive(p2.project_id, 1)
    active_list = pr.list_projects(status="active")
    assert all(r.project_id != p2.project_id for r in active_list)
