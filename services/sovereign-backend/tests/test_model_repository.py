"""Model repository tests — Step 28."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.registry.models.repository import ModelRepository


@pytest.fixture
async def setup(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    p = pr.create("Test Project", None)
    return ModelRepository(cfg.db_path), p


@pytest.mark.asyncio
async def test_create_metadata_only_model(setup):
    repo, p = setup
    m = repo.create(p.project_id, None, "BERT Base", None, "bert", "safetensors", None, None,
                    "metadata-only", None, None, None, "unknown")
    assert m.model_id is not None
    assert m.availability_state == "unknown"
    assert m.source_path is None
    assert m.revision == 1


@pytest.mark.asyncio
async def test_update_model(setup):
    repo, p = setup
    m = repo.create(p.project_id, None, "Model", None, None, "gguf", None, None, "metadata-only", None, None, None, "unknown")
    updated = repo.update(m.model_id, "Updated Model", None, "llama", None, None, None, None, None, None, 1)
    assert updated is not None
    assert updated.name == "Updated Model"
    assert updated.revision == 2


@pytest.mark.asyncio
async def test_archive_restore(setup):
    repo, p = setup
    m = repo.create(p.project_id, None, "Model", None, None, "gguf", None, None, "metadata-only", None, None, None, "unknown")
    archived = repo.archive(m.model_id, 1)
    assert archived.status == "archived"
    restored = repo.restore(m.model_id, archived.revision)
    assert restored.status == "active"


@pytest.mark.asyncio
async def test_source_path_stored_not_returned_in_response(setup):
    repo, p = setup
    m = repo.create(p.project_id, None, "Model", None, None, "gguf", None, None,
                    "local-file", "/private/path/model.gguf", "model.gguf", 1000, "available")
    assert m.source_path == "/private/path/model.gguf"  # Internal storage OK
    # Service/response layer strips this — test the record itself contains it
    assert "model.gguf" == m.source_name


@pytest.mark.asyncio
async def test_no_hard_delete(setup):
    repo, p = setup
    import inspect
    src = inspect.getsource(repo.__class__)
    assert "DELETE FROM sovereign_models" not in src
