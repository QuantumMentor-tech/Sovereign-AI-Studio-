"""Step 34 backend contract verification."""
import pathlib
import pytest

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
MP_DIR = BASE / "model_profiles"
API_ROUTES = BASE / "api" / "routes"
TASKS_DIR = BASE / "tasks"
DB_DIR = BASE / "database"


def test_migration_v9_exists():
    assert (DB_DIR / "migration_definitions" / "v0009_quantization_model_profiles.py").exists()


def test_model_profiles_package():
    assert (MP_DIR / "__init__.py").exists()


def test_quantization_module():
    assert (MP_DIR / "quantization.py").exists()


def test_models_module():
    assert (MP_DIR / "models.py").exists()


def test_repository_module():
    assert (MP_DIR / "repository.py").exists()


def test_service_module():
    assert (MP_DIR / "service.py").exists()


def test_validation_module():
    assert (MP_DIR / "validation.py").exists()


def test_compatibility_module():
    assert (MP_DIR / "compatibility.py").exists()


def test_memory_estimation_module():
    assert (MP_DIR / "memory_estimation.py").exists()


def test_recommendations_module():
    assert (MP_DIR / "recommendations.py").exists()


def test_profile_test_task():
    assert (TASKS_DIR / "model_profile_test.py").exists()


def test_model_profiles_route():
    assert (API_ROUTES / "model_profiles.py").exists()


def test_latest_version_is_9():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 14  # updated in Step 42


def test_all_migrations_has_9():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    assert len(ALL_MIGRATIONS) == 14  # updated in Step 42


def test_production_registry_has_4_tasks():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    assert registry.count == 6  # updated in Step 42


def test_profile_test_task_registered():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    task = registry.resolve("models.test-profile", "1.0")
    assert task is not None


def test_profile_hard_limits():
    from sovereign_backend.model_profiles.models import ProfileCreate
    import pytest
    with pytest.raises(Exception):
        ProfileCreate(
            name="Test",
            runtime_adapter_id="llama-cpp",
            compute_mode="cpu",
            context_size=200000,  # Exceeds max
            cpu_threads=4, batch_size=512,
            gpu_offload_layers=0, memory_map_enabled=True,
            memory_lock_enabled=False, execution_timeout_seconds=120,
        )


def test_no_quantization_execution():
    import inspect
    from sovereign_backend.model_profiles import quantization as q
    src = inspect.getsource(q)
    assert "subprocess" not in src
    assert "os.system" not in src
    assert "exec(" not in src


def test_profile_response_no_prompt_field():
    from sovereign_backend.model_profiles.models import ProfileResponse
    fields = set(ProfileResponse.model_fields.keys())
    assert "prompt" not in fields
    assert "system_prompt" not in fields


def test_profile_no_executable_path():
    from sovereign_backend.model_profiles.models import ProfileCreate
    fields = set(ProfileCreate.model_fields.keys())
    assert "executable_path" not in fields
    assert "command" not in fields
    assert "env" not in fields


def test_route_registered(client, auth_header):
    resp = client.get("/api/v1/models/m1/profiles", headers=auth_header)
    assert resp.status_code != 404


def test_no_forgemind_in_profiles():
    import inspect
    from sovereign_backend.model_profiles import service as svc_mod
    src = inspect.getsource(svc_mod)
    assert "forgemind" not in src.lower()
    assert "from main" not in src
