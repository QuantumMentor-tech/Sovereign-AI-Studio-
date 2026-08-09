"""Registry restart persistence tests — Step 28."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.registry.models.repository import ModelRepository
from sovereign_backend.registry.datasets.repository import DatasetRepository


@pytest.mark.asyncio
async def test_models_survive_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    p = pr.create("Project", None)
    repo = ModelRepository(cfg.db_path)
    m = repo.create(p.project_id, None, "BERT", None, "bert", "safetensors", None, None,
                    "metadata-only", None, None, None, "unknown")

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    repo2 = ModelRepository(cfg.db_path)
    m2 = repo2.get(m.model_id)
    assert m2 is not None
    assert m2.name == "BERT"


@pytest.mark.asyncio
async def test_datasets_survive_restart(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    p = pr.create("Project", None)
    repo = DatasetRepository(cfg.db_path)
    d = repo.create(p.project_id, None, "MyDataset", None, "jsonl", None, None,
                    "metadata-only", None, None, None, "unknown")

    mgr2 = DatabaseManager(cfg)
    await mgr2.initialize()
    repo2 = DatasetRepository(cfg.db_path)
    d2 = repo2.get(d.dataset_id)
    assert d2 is not None
    assert d2.name == "MyDataset"
