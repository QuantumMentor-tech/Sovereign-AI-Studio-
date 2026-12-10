"""Step 33 backend contract verification."""
import pathlib
import pytest

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
RUNTIME_DIR = BASE / "runtime"
API_ROUTES = BASE / "api" / "routes"
TASKS_DIR = BASE / "tasks"
DB_DIR = BASE / "database"


def test_migration_v8_exists():
    assert (DB_DIR / "migration_definitions" / "v0008_local_runtime_adapters.py").exists()


def test_runtime_package_exists():
    assert (RUNTIME_DIR / "__init__.py").exists()


def test_runtime_models_exists():
    assert (RUNTIME_DIR / "models.py").exists()


def test_runtime_limits_exists():
    assert (RUNTIME_DIR / "limits.py").exists()


def test_runtime_errors_exists():
    assert (RUNTIME_DIR / "errors.py").exists()


def test_adapter_registry_exists():
    assert (RUNTIME_DIR / "adapter_registry.py").exists()


def test_compatibility_exists():
    assert (RUNTIME_DIR / "compatibility.py").exists()


def test_coordinator_exists():
    assert (RUNTIME_DIR / "coordinator.py").exists()


def test_resource_guard_exists():
    assert (RUNTIME_DIR / "resource_guard.py").exists()


def test_adapters_package_exists():
    assert (RUNTIME_DIR / "adapters" / "__init__.py").exists()
    for f in ("base.py", "llama_cpp.py", "transformers.py"):
        assert (RUNTIME_DIR / "adapters" / f).exists(), f"Missing: {f}"


def test_generation_task_exists():
    assert (TASKS_DIR / "model_generation.py").exists()


def test_runtime_route_exists():
    assert (API_ROUTES / "runtime.py").exists()


def test_latest_version_is_8():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 14  # updated in Step 42


def test_all_migrations_has_8():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    assert len(ALL_MIGRATIONS) == 14  # updated in Step 42


def test_production_registry_has_4_tasks():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    assert registry.count == 6  # updated in Step 42


def test_generate_once_task_registered():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    task = registry.resolve("models.generate-once", "1.0")
    assert task is not None
    assert task.display_name == "Generate (One-Shot)"


def test_two_production_adapters():
    from sovereign_backend.runtime.adapter_registry import build_default_registry
    registry = build_default_registry()
    assert registry.count == 2
    ids = [a.adapter_id for a in registry.all_adapters()]
    assert "llama-cpp" in ids
    assert "transformers" in ids


def test_runtime_models_no_prompt_field():
    """GenerateOnceResult must not return prompt."""
    from sovereign_backend.runtime.models import GenerateOnceResult
    fields = set(GenerateOnceResult.model_fields.keys())
    assert "prompt" not in fields
    assert "input_prompt" not in fields


def test_runtime_models_no_path_field():
    from sovereign_backend.runtime.models import GenerateOnceResult, AdapterInfo
    for model in (GenerateOnceResult, AdapterInfo):
        fields = set(model.model_fields.keys())
        assert "executable_path" not in fields
        assert "model_path" not in fields


def test_runtime_limits():
    from sovereign_backend.runtime.limits import (
        MAX_PROMPT_CHARS, MAX_NEW_TOKENS, EXECUTION_TIMEOUT_SECONDS,
        MAX_SIMULTANEOUS_INFERENCE_JOBS,
    )
    assert MAX_PROMPT_CHARS == 4000
    assert MAX_NEW_TOKENS == 128
    assert EXECUTION_TIMEOUT_SECONDS == 120.0
    assert MAX_SIMULTANEOUS_INFERENCE_JOBS == 1


def test_runtime_route_registered(client, auth_header):
    resp = client.get("/api/v1/runtime/adapters", headers=auth_header)
    assert resp.status_code != 404


def test_runtime_status_route_registered(client, auth_header):
    resp = client.get("/api/v1/runtime/status", headers=auth_header)
    assert resp.status_code != 404


def test_coordinator_in_lifecycle():
    import inspect
    import sovereign_backend.lifecycle as lc
    src = inspect.getsource(lc)
    assert "runtime_coordinator" in src
    assert "RuntimeCoordinator" in src


def test_no_prompt_persistence():
    import inspect
    from sovereign_backend.tasks import model_generation as mg
    src = inspect.getsource(mg)
    # Prompt must not be stored to DB
    assert "INSERT" not in src
    assert "save_prompt" not in src
