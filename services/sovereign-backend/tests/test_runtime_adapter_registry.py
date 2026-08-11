"""Runtime adapter registry tests — Step 33."""
import pytest
from sovereign_backend.runtime.adapter_registry import AdapterRegistry, build_default_registry
from sovereign_backend.runtime.adapters.llama_cpp import LlamaCppAdapter
from sovereign_backend.runtime.adapters.transformers import TransformersAdapter


def test_registry_has_two_adapters():
    registry = build_default_registry()
    assert registry.count == 2


def test_registry_has_llama_cpp():
    registry = build_default_registry()
    adapter = registry.get("llama-cpp")
    assert adapter is not None
    assert isinstance(adapter, LlamaCppAdapter)


def test_registry_has_transformers():
    registry = build_default_registry()
    adapter = registry.get("transformers")
    assert adapter is not None
    assert isinstance(adapter, TransformersAdapter)


def test_duplicate_adapter_rejected():
    registry = AdapterRegistry()
    registry.register(LlamaCppAdapter())
    with pytest.raises(ValueError, match="Duplicate"):
        registry.register(LlamaCppAdapter())


def test_all_adapters_ordered():
    registry = build_default_registry()
    adapters = registry.all_adapters()
    assert len(adapters) == 2
    assert adapters[0].adapter_id == "llama-cpp"
    assert adapters[1].adapter_id == "transformers"


def test_unknown_adapter_returns_none():
    registry = build_default_registry()
    assert registry.get("unknown-adapter") is None


def test_llama_cpp_package_kinds():
    adapter = LlamaCppAdapter()
    assert "gguf" in adapter.supported_package_kinds


def test_transformers_package_kinds():
    adapter = TransformersAdapter()
    assert "transformers-package" in adapter.supported_package_kinds
    assert "safetensors-package" in adapter.supported_package_kinds


def test_adapter_versions_non_empty():
    for adapter in build_default_registry().all_adapters():
        assert adapter.adapter_version
        assert len(adapter.adapter_version) > 0
