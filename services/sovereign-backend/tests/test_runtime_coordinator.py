"""Runtime coordinator tests — Step 33."""
import asyncio
import threading
import pytest
from unittest.mock import MagicMock, patch
from sovereign_backend.runtime.coordinator import RuntimeCoordinator
from sovereign_backend.runtime.adapter_registry import AdapterRegistry
from sovereign_backend.runtime.adapters.llama_cpp import LlamaCppAdapter
from sovereign_backend.runtime.models import GenerateOnceRequest, GenerateOnceResult


def _make_coordinator(tmp_path=None):
    from sovereign_backend.database.config import DatabaseConfig
    registry = AdapterRegistry()
    registry.register(LlamaCppAdapter())
    return RuntimeCoordinator(db_path=tmp_path, registry=registry)


def test_coordinator_initial_status():
    coord = _make_coordinator()
    status = coord.get_status()
    assert status.state == "available"
    assert status.active_job_id is None
    assert "llama-cpp" in status.available_adapters


def test_coordinator_probe_returns_results():
    coord = _make_coordinator()
    with patch("shutil.which", return_value=None):
        results = coord.probe_all()
    assert len(results) == 1
    assert results[0].adapter_id == "llama-cpp"
    assert results[0].availability_state == "not-installed"


def test_coordinator_one_active_execution():
    """Second concurrent call must fail immediately (not block)."""
    coord = _make_coordinator()
    # Acquire execution lock manually to simulate active job
    acquired = coord._execution_lock.acquire(blocking=False)
    assert acquired

    try:
        request = GenerateOnceRequest(model_id="m1", prompt="Hi", maximum_new_tokens=5)
        result = coord.generate_once_sync("job-2", request, "llama-cpp")
        assert result.finish_reason == "runtime-error"
        assert any("busy" in w.lower() for w in result.runtime_warnings)
    finally:
        coord._execution_lock.release()


def test_coordinator_stop_no_active():
    coord = _make_coordinator()
    had_active = coord.stop_current()
    assert had_active is False


def test_coordinator_shutdown():
    coord = _make_coordinator()
    coord.shutdown()
    assert coord._state == "stopped"


def test_coordinator_list_adapters_no_paths():
    coord = _make_coordinator()
    adapters = coord.list_adapters()
    for a in adapters:
        # Must not contain executable paths
        info_dict = a.model_dump()
        assert "executable" not in info_dict
        assert "executable_path" not in info_dict


@pytest.mark.asyncio
async def test_coordinator_with_db(tmp_path):
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    coord = RuntimeCoordinator(db_path=mgr._config.db_path)
    with patch("shutil.which", return_value=None):
        results = coord.probe_all()
    assert len(results) == 2  # llama-cpp + transformers
