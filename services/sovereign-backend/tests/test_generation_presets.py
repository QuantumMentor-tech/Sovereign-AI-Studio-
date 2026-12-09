"""Generation preset validation and adapter compatibility tests — Step 35."""
import asyncio
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.generation_presets.models import (
    GenerationPresetCreate,
    GenerationPresetUpdate,
)
from sovereign_backend.generation_presets.service import GenerationPresetService
from sovereign_backend.projects.models import ProjectCreateRequest
from sovereign_backend.projects.service import ProjectService


@pytest.fixture
def preset_env(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    proj, _ = asyncio.run(ProjectService(cfg.db_path, cfg.busy_timeout_ms).create_project(ProjectCreateRequest(name="Preset Proj")))
    svc = GenerationPresetService(cfg.db_path, cfg.busy_timeout_ms)
    return svc, proj.project_id


def test_preset_validation_bounds():
    with pytest.raises(ValueError):
        GenerationPresetCreate(project_id="p1", name="Bad Temp", temperature=2.5)
    with pytest.raises(ValueError):
        GenerationPresetCreate(project_id="p1", name="Bad TopP", top_p=0.0)
    with pytest.raises(ValueError):
        GenerationPresetCreate(project_id="p1", name="Bad Tokens", maximum_new_tokens=4096)
    with pytest.raises(ValueError):
        GenerationPresetCreate(
            project_id="p1",
            name="Too Many Stops",
            stop_sequences=[f"s{i}" for i in range(9)],
        )


def test_preset_compatibility_non_mutating(preset_env):
    svc, project_id = preset_env
    preset = svc.create_preset(GenerationPresetCreate(
        project_id=project_id,
        name="Balanced",
        temperature=0.6,
        top_p=0.9,
        top_k=40,
        repetition_penalty=1.1,
        maximum_new_tokens=256,
        seed=42,
        stop_sequences=["END"],
    ))
    res_llama = svc.check_compatibility(preset.preset_id, "llama-cpp")
    assert res_llama is not None
    assert res_llama.overall_state == "supported"

    res_tf = svc.check_compatibility(preset.preset_id, "transformers")
    assert res_tf is not None
    assert res_tf.overall_state == "partially-supported"
    assert len(res_tf.warnings) >= 1

    # Saved preset must remain unmutated
    reloaded = svc.get_preset(preset.preset_id)
    assert reloaded is not None and reloaded.revision == 1 and reloaded.seed == 42

    updated = svc.update_preset(
        preset.preset_id,
        GenerationPresetUpdate(expected_revision=1, temperature=0.4),
    )
    assert updated is not None and updated.revision == 2
