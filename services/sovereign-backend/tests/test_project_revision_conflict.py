"""Project revision conflict tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository


@pytest.fixture
async def repo(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return ProjectRepository(cfg.db_path)


@pytest.mark.asyncio
async def test_update_correct_revision(repo):
    p = repo.create("Test", None)
    result = repo.update(p.project_id, "Updated", None, 1)
    assert result is not None
    assert result.revision == 2


@pytest.mark.asyncio
async def test_update_wrong_revision(repo):
    p = repo.create("Test", None)
    result = repo.update(p.project_id, "Updated", None, 5)
    assert result is None


@pytest.mark.asyncio
async def test_archive_wrong_revision(repo):
    p = repo.create("Test", None)
    result = repo.archive(p.project_id, 99)
    assert result is None


@pytest.mark.asyncio
async def test_revision_monotonically_increases(repo):
    p = repo.create("Test", None)
    p2 = repo.update(p.project_id, "V2", None, 1)
    p3 = repo.update(p.project_id, "V3", None, 2)
    assert p3.revision == 3


@pytest.mark.asyncio
async def test_stale_revision_after_update_fails(repo):
    p = repo.create("Test", None)
    repo.update(p.project_id, "Updated", None, 1)
    # Try with old revision
    result = repo.update(p.project_id, "Stale", None, 1)
    assert result is None
