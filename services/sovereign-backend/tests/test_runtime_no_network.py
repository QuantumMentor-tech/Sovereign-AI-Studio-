"""Runtime no-network, no-prompt-log, no-path tests — Step 33."""
import pytest


def test_llama_cpp_no_network_imports():
    import inspect
    from sovereign_backend.runtime.adapters import llama_cpp as lc
    src = inspect.getsource(lc)
    assert "import requests" not in src
    assert "urllib.request" not in src
    assert "socket.connect" not in src


def test_transformers_no_remote_calls():
    import inspect
    from sovereign_backend.runtime.adapters import transformers as tf
    src = inspect.getsource(tf)
    assert "hub.download" not in src
    assert "snapshot_download" not in src
    # local_files_only must be True
    assert "local_files_only=True" in src


def test_no_prompt_in_llama_logs():
    import inspect
    from sovereign_backend.runtime.adapters import llama_cpp as lc
    src = inspect.getsource(lc)
    # No log statement should reference the prompt
    lines = src.splitlines()
    for line in lines:
        if "logger." in line and "prompt" in line:
            pytest.fail(f"Prompt referenced in log: {line.strip()}")


def test_no_output_in_llama_logs():
    import inspect
    from sovereign_backend.runtime.adapters import llama_cpp as lc
    src = inspect.getsource(lc)
    lines = src.splitlines()
    for line in lines:
        if "logger." in line and "raw_text" in line:
            pytest.fail(f"Output text referenced in log: {line.strip()}")


def test_coordinator_no_path_exposure():
    import inspect
    from sovereign_backend.runtime import coordinator as coord_mod
    src = inspect.getsource(coord_mod)
    # Coordinator must not return source paths in list_adapters or get_status
    assert "source_path_private" not in src.split("def list_adapters")[1].split("def ")[0]


def test_no_forgemind_in_runtime():
    import inspect
    from sovereign_backend.runtime import coordinator, adapter_registry
    for mod in (coordinator, adapter_registry):
        src = inspect.getsource(mod)
        assert "forgemind" not in src.lower()
        assert "from main" not in src
        assert "import main" not in src


def test_runtime_limits_constants():
    from sovereign_backend.runtime.limits import (
        MAX_PROMPT_CHARS, MAX_NEW_TOKENS, EXECUTION_TIMEOUT_SECONDS,
        MAX_OUTPUT_BYTES, MAX_SIMULTANEOUS_INFERENCE_JOBS, MAX_PREPARED_BINDINGS,
    )
    assert MAX_PROMPT_CHARS == 4000
    assert MAX_NEW_TOKENS == 128
    assert EXECUTION_TIMEOUT_SECONDS == 120.0
    assert MAX_OUTPUT_BYTES == 1 * 1024 * 1024
    assert MAX_SIMULTANEOUS_INFERENCE_JOBS == 1
    assert MAX_PREPARED_BINDINGS == 1
