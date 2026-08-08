"""Project repository tests — Step 27."""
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
async def test_create_project(repo):
    p = repo.create("My Project", "A description")
    assert p.project_id is not None
    assert p.name == "My Project"
    assert p.status == "active"
    assert p.revision == 1


@pytest.mark.asyncio
async def test_get_project(repo):
    p = repo.create("Test", None)
    found = repo.get(p.project_id)
    assert found is not None
    assert found.name == "Test"


@pytest.mark.asyncio
async def test_update_project(repo):
    p = repo.create("Original", None)
    updated = repo.update(p.project_id, "Updated", "New desc", 1)
    assert updated is not None
    assert updated.name == "Updated"
    assert updated.revision == 2


@pytest.mark.asyncio
async def test_update_revision_conflict(repo):
    p = repo.create("Original", None)
    result = repo.update(p.project_id, "Updated", None, 99)
    assert result is None


@pytest.mark.asyncio
async def test_archive_project(repo):
    p = repo.create("Archive Me", None)
    archived = repo.archive(p.project_id, 1)
    assert archived is not None
    assert archived.status == "archived"
    assert archived.archived_at is not None


@pytest.mark.asyncio
async def test_restore_project(repo):
    p = repo.create("Archive Me", None)
    repo.archive(p.project_id, 1)
    p2 = repo.get(p.project_id)
    restored = repo.restore(p.project_id, p2.revision)
    assert restored is not None
    assert restored.status == "active"
    assert restored.archived_at is None


@pytest.mark.asyncio
async def test_list_projects_by_status(repo):
    repo.create("Active 1", None)
    p2 = repo.create("To Archive", None)
    repo.archive(p2.project_id, 1)
    active = repo.list_projects(status="active")
    archived = repo.list_projects(status="archived")
    assert len(active) == 1
    assert len(archived) == 1


@pytest.mark.asyncio
async def test_name_uniqueness_case_insensitive(repo):
    repo.create("My Project", None)
    existing = repo.get_by_name("my project")
    assert existing is not None
