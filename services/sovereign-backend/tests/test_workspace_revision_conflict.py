"""Workspace revision conflict tests — Step 27."""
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
    w = wr.create(p.project_id, "WS", None, "general")
    return wr, w


@pytest.mark.asyncio
async def test_update_correct_revision(setup):
    wr, w = setup
    result = wr.update(w.workspace_id, "Updated", None, 1)
    assert result is not None
    assert result.revision == 2


@pytest.mark.asyncio
async def test_update_wrong_revision(setup):
    wr, w = setup
    result = wr.update(w.workspace_id, "Updated", None, 5)
    assert result is None


@pytest.mark.asyncio
async def test_selection_revision_conflict(setup):
    wr, w = setup
    wr.set_selection(None, None, 1)
    result = wr.set_selection(None, None, 1)  # Same revision again
    assert result is None


@pytest.mark.asyncio
async def test_selection_revision_increments(setup):
    wr, w = setup
    sel1 = wr.set_selection(None, None, 1)
    assert sel1.revision == 2
    sel2 = wr.set_selection(None, None, 2)
    assert sel2.revision == 3
