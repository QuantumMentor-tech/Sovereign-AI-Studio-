"""Workspace archive and restore tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.workspaces.repository import WorkspaceRepository


@pytest.fixture
async def setup(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Project", None)
    return pr, wr, p


@pytest.mark.asyncio
async def test_archive_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    archived = wr.archive(w.workspace_id, 1)
    assert archived.status == "archived"
    assert archived.archived_at is not None


@pytest.mark.asyncio
async def test_restore_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    wr.archive(w.workspace_id, 1)
    w2 = wr.get(w.workspace_id)
    restored = wr.restore(w.workspace_id, w2.revision)
    assert restored is not None
    assert restored.status == "active"
    assert restored.archived_at is None


@pytest.mark.asyncio
async def test_restore_fails_if_project_archived(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    wr.archive(w.workspace_id, 1)
    pr.archive(p.project_id, 1)
    w2 = wr.get(w.workspace_id)
    result = wr.restore(w.workspace_id, w2.revision)
    assert result is None


@pytest.mark.asyncio
async def test_archive_clears_selection(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    wr.set_selection(p.project_id, w.workspace_id, 1)
    wr.archive(w.workspace_id, 1)
    wr.clear_selection_for_workspace(w.workspace_id)
    sel = wr.get_selection()
    assert sel.active_workspace_id is None
