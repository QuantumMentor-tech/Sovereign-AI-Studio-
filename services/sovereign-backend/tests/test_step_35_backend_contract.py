"""Step 35 backend contract verification."""
import inspect
import pathlib

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"


def test_step_35_packages_and_files_exist():
    expected = [
        BASE / "prompts" / "__init__.py",
        BASE / "prompts" / "models.py",
        BASE / "prompts" / "repository.py",
        BASE / "prompts" / "service.py",
        BASE / "prompts" / "validation.py",
        BASE / "generation_presets" / "__init__.py",
        BASE / "generation_presets" / "models.py",
        BASE / "generation_presets" / "repository.py",
        BASE / "generation_presets" / "service.py",
        BASE / "generation_presets" / "compatibility.py",
        BASE / "sessions" / "__init__.py",
        BASE / "sessions" / "models.py",
        BASE / "sessions" / "repository.py",
        BASE / "sessions" / "service.py",
        BASE / "sessions" / "context_planner.py",
        BASE / "sessions" / "token_estimation.py",
        BASE / "sessions" / "prompt_renderer.py",
        BASE / "sessions" / "generation_service.py",
        BASE / "tasks" / "session_generation.py",
        BASE / "api" / "routes" / "prompt_templates.py",
        BASE / "api" / "routes" / "generation_presets.py",
        BASE / "api" / "routes" / "generation_sessions.py",
        BASE / "database" / "migration_definitions" / "v0010_prompt_context_sessions.py",
    ]
    for p in expected:
        assert p.exists(), f"Missing Step 35 file: {p}"


def test_latest_version_is_10():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 22  # updated in Step 50


def test_production_registry_has_5_tasks():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    assert registry.count == 6  # updated in Step 43
    assert registry.resolve("models.generate-session-response", "1.0") is not None


def test_no_network_calls_in_step_35_modules():
    from sovereign_backend.sessions import token_estimation, context_planner, generation_service
    for mod in (token_estimation, context_planner, generation_service):
        src = inspect.getsource(mod)
        assert "requests" not in src
        assert "httpx" not in src
        assert "urllib" not in src
