"""Profile validation and memory estimation tests — Step 34."""
import pytest
from sovereign_backend.model_profiles.models import ProfileCreate, ProfileUpdate
from sovereign_backend.model_profiles.validation import validate_profile_create, evaluate_compatibility
from sovereign_backend.model_profiles.memory_estimation import estimate_memory


def _valid_profile(**overrides):
    defaults = {
        "name": "My Profile",
        "runtime_adapter_id": "llama-cpp",
        "compute_mode": "automatic",
        "context_size": 2048,
        "cpu_threads": 4,
        "batch_size": 512,
        "gpu_offload_layers": 0,
        "memory_map_enabled": True,
        "memory_lock_enabled": False,
        "execution_timeout_seconds": 120,
    }
    defaults.update(overrides)
    return ProfileCreate(**defaults)


def test_valid_profile_no_errors():
    profile = _valid_profile()
    errors = validate_profile_create(profile)
    assert errors == []


def test_empty_name_rejected():
    with pytest.raises(Exception):
        _valid_profile(name="")


def test_name_too_long_rejected():
    with pytest.raises(Exception):
        _valid_profile(name="A" * 101)


def test_context_size_too_small():
    with pytest.raises(Exception):
        _valid_profile(context_size=100)


def test_context_size_too_large():
    with pytest.raises(Exception):
        _valid_profile(context_size=200000)


def test_cpu_threads_zero():
    with pytest.raises(Exception):
        _valid_profile(cpu_threads=0)


def test_batch_size_too_large():
    with pytest.raises(Exception):
        _valid_profile(batch_size=5000)


def test_timeout_too_short():
    with pytest.raises(Exception):
        _valid_profile(execution_timeout_seconds=5)


def test_timeout_too_long():
    with pytest.raises(Exception):
        _valid_profile(execution_timeout_seconds=700)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", ""),
        ("context_size", 200000),
        ("cpu_threads", 0),
        ("batch_size", 5000),
        ("gpu_offload_layers", -1),
        ("execution_timeout_seconds", 5),
    ],
)
def test_profile_update_enforces_creation_limits(field, value):
    with pytest.raises(Exception):
        ProfileUpdate(**{field: value})


def test_profile_update_normalizes_name():
    update = ProfileUpdate(name="  Updated Profile  ")
    assert update.name == "Updated Profile"


@pytest.mark.parametrize(
    "forbidden_field",
    [
        "prompt",
        "system_prompt",
        "backend_path",
        "executable_path",
        "runtime_arguments",
        "shell_command",
        "environment",
    ],
)
def test_profile_create_rejects_forbidden_fields(forbidden_field):
    with pytest.raises(Exception):
        _valid_profile(**{forbidden_field: "not-allowed"})


@pytest.mark.parametrize(
    "forbidden_field",
    ["prompt", "executable_path", "runtime_arguments", "environment"],
)
def test_profile_update_rejects_forbidden_fields(forbidden_field):
    with pytest.raises(Exception):
        ProfileUpdate(**{forbidden_field: "not-allowed"})


def test_compatibility_missing_source():
    result = evaluate_compatibility(
        "p1", "m1", {}, None,
        model_source_available=False,
        hardware_snapshot=None,
        adapter_state=None,
    )
    assert result.compatibility_state == "incompatible"
    assert "source_missing" in result.reasons


def test_compatibility_adapter_not_installed():
    result = evaluate_compatibility(
        "p1", "m1", {"compute_mode": "cpu", "context_size": 2048},
        None,
        model_source_available=True,
        hardware_snapshot=None,
        adapter_state="not-installed",
    )
    assert result.compatibility_state == "incompatible"


def test_compatibility_unknown_without_adapter_state():
    result = evaluate_compatibility(
        "p1", "m1", {"compute_mode": "cpu", "context_size": 2048},
        None,
        model_source_available=True,
        hardware_snapshot=None,
        adapter_state=None,
    )
    assert result.compatibility_state == "unknown"
    assert "adapter_state_unknown" in result.reasons


def test_compatibility_ok():
    result = evaluate_compatibility(
        "p1", "m1",
        {"compute_mode": "cpu", "context_size": 2048, "gpu_offload_layers": 0, "cpu_threads": 4},
        {"context_length": 4096},
        model_source_available=True,
        hardware_snapshot=None,
        adapter_state="supported",
    )
    assert result.compatibility_state in ("compatible", "compatible-with-warning")


def test_memory_estimate_gguf():
    est = estimate_memory("m1", 4 * 1024**3, "gguf", None, context_size=2048)
    assert est.estimated_minimum_bytes is not None
    assert est.estimated_minimum_bytes > 0
    assert est.estimated_recommended_bytes >= est.estimated_minimum_bytes


def test_memory_estimate_no_size():
    est = estimate_memory("m1", None, "gguf", None)
    assert est.confidence == "unknown"
    assert len(est.assumptions) > 0


def test_memory_estimate_shows_assumptions():
    est = estimate_memory("m1", 2 * 1024**3, "gguf", None)
    assert len(est.assumptions) > 0


def test_memory_estimate_accounts_for_context_and_hidden_width():
    metadata = {"block_count": 32, "embedding_length": 4096}
    short = estimate_memory("m1", 2 * 1024**3, "gguf", metadata, context_size=2048)
    long = estimate_memory("m1", 2 * 1024**3, "gguf", metadata, context_size=8192)
    expected_growth = 6144 * 32 * 4096 * 2 * 2
    assert long.estimated_recommended_bytes - short.estimated_recommended_bytes >= expected_growth


def test_transformers_memory_estimate_accounts_for_context():
    short = estimate_memory("m1", 2 * 1024**3, "transformers-package", None, context_size=2048)
    long = estimate_memory("m1", 2 * 1024**3, "transformers-package", None, context_size=8192)
    assert long.estimated_recommended_bytes > short.estimated_recommended_bytes


def test_transformers_rejects_unsupported_gpu_layer_offload():
    result = evaluate_compatibility(
        "profile-1", "model-1",
        {"runtime_adapter_id": "transformers", "gpu_offload_layers": 1},
        None, True, None, "supported",
    )
    assert result.compatibility_state == "incompatible"
    assert result.reasons == ["transformers_gpu_layers_unsupported"]


def test_transformers_warns_when_safetensors_memory_mapping_is_disabled():
    result = evaluate_compatibility(
        "profile-1", "model-1",
        {"runtime_adapter_id": "transformers", "memory_map_enabled": False},
        None, True, None, "supported",
    )
    assert result.compatibility_state == "compatible-with-warning"
    assert "transformers_memory_map_required" in result.reasons


def test_transformers_reports_batch_size_as_not_applicable():
    result = evaluate_compatibility(
        "profile-1", "model-1",
        {"runtime_adapter_id": "transformers", "batch_size": 256},
        None, True, None, "supported",
    )
    assert result.compatibility_state == "compatible-with-warning"
    assert "transformers_batch_size_not_applicable" in result.reasons
