"""Behavioral tests for the Step 34 profile smoke-test task."""
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from sovereign_backend.runtime.models import RuntimeProfileOptions
from sovereign_backend.tasks.model_profile_test import (
    _compatibility_error,
    _runtime_options_from_profile,
)


def test_runtime_options_are_assembled_from_persisted_profile_fields():
    profile = SimpleNamespace(
        compute_mode="accelerator-preferred",
        context_size=8192,
        cpu_threads=8,
        batch_size=128,
        gpu_offload_layers=24,
        memory_map_enabled=False,
        memory_lock_enabled=True,
        execution_timeout_seconds=90,
    )
    options = _runtime_options_from_profile(profile)
    assert options.model_dump() == {
        "compute_mode": "accelerator-preferred",
        "context_size": 8192,
        "cpu_threads": 8,
        "batch_size": 128,
        "gpu_offload_layers": 24,
        "memory_map_enabled": False,
        "memory_lock_enabled": True,
        "execution_timeout_seconds": 90,
    }


def test_runtime_options_reject_arbitrary_arguments():
    with pytest.raises(ValidationError):
        RuntimeProfileOptions(command="unsafe")


def test_profile_task_schema_rejects_extra_properties():
    from sovereign_backend.tasks.catalog import build_production_registry
    definition = build_production_registry().resolve("models.test-profile", "1.0")
    assert definition is not None
    assert definition.parameter_schema["additional_properties"] is False


def test_profile_task_timeout_covers_maximum_profile_timeout():
    from sovereign_backend.tasks.catalog import build_production_registry
    definition = build_production_registry().resolve("models.test-profile", "1.0")
    assert definition is not None
    assert definition.timeout_seconds >= 630


def test_profile_test_blocks_unknown_adapter_compatibility():
    error = _compatibility_error("unknown")
    assert error is not None
    assert "probe runtime adapters" in error