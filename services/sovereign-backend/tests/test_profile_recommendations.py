"""Profile recommendation tests — Step 34."""
import pytest
from sovereign_backend.model_profiles.recommendations import generate_recommendation


def _hw_snapshot(total_gib=16, avail_gib=8, tier="standard", has_gpu=False):
    devices = []
    if has_gpu:
        devices.append({"detection_status": "detected", "compute_backend_hint": "cuda",
                         "memory_total_bytes": 8 * 1024**3})
    return {
        "resource_tier": tier,
        "memory": {"total_bytes": total_gib * 1024**3, "available_bytes": avail_gib * 1024**3},
        "cpu": {"logical_core_count": 8},
        "devices": devices,
    }


def test_recommendation_returns_valid():
    rec = generate_recommendation("m1", 4 * 1024**3, "gguf", None, _hw_snapshot())
    assert rec.model_id == "m1"
    assert rec.expires_at
    assert rec.suggested_compute_mode is not None


def test_recommendation_constrained_tier():
    rec = generate_recommendation("m1", 2 * 1024**3, "gguf", None,
                                  _hw_snapshot(total_gib=4, avail_gib=3, tier="constrained"))
    assert rec.suggested_context_size is not None
    assert rec.suggested_context_size <= 1024


def test_recommendation_cpu_only():
    rec = generate_recommendation("m1", 1 * 1024**3, "gguf", None, _hw_snapshot())
    assert rec.suggested_compute_mode == "cpu"


def test_recommendation_with_gpu():
    rec = generate_recommendation("m1", 4 * 1024**3, "gguf", None,
                                  _hw_snapshot(has_gpu=True))
    assert rec.suggested_compute_mode == "accelerator-preferred"


def test_recommendation_advisory_only():
    """Recommendations must be advisory — not auto-applied."""
    from sovereign_backend.model_profiles.recommendations import generate_recommendation
    import inspect
    src = inspect.getsource(generate_recommendation)
    # Must not auto-save to profiles table
    assert "sovereign_model_profiles" not in src
    assert "INSERT INTO sovereign_model_profiles" not in src


def test_recommendation_no_hardware_fingerprint():
    """Recommendation must not create a hardware fingerprint."""
    from sovereign_backend.model_profiles.recommendations import generate_recommendation
    import inspect
    src = inspect.getsource(generate_recommendation)
    assert "hash(" not in src
    assert "machine_id" not in src


def test_recommendation_reasons_non_empty():
    rec = generate_recommendation("m1", 2 * 1024**3, "gguf", None, _hw_snapshot())
    assert len(rec.reasons) > 0


def test_recommendation_confidence_inferred():
    rec = generate_recommendation("m1", 1 * 1024**3, "gguf", None, _hw_snapshot())
    assert rec.confidence == "inferred"
