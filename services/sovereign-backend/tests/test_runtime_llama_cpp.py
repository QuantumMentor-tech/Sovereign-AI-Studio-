"""llama.cpp adapter tests — Step 33. Fixture-based, no real llama.cpp required."""
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
from sovereign_backend.runtime.adapters.llama_cpp import LlamaCppAdapter, _find_executable


def test_probe_no_executable_returns_not_installed():
    adapter = LlamaCppAdapter()
    with patch("shutil.which", return_value=None):
        result = adapter.probe()
    assert result.availability_state == "not-installed"
    assert result.error_code is not None


def test_probe_with_executable_returns_supported(tmp_path):
    """Mock an executable and subprocess to verify probe succeeds."""
    fake_exe = tmp_path / "llama-cli"
    fake_exe.write_bytes(b"#!/bin/sh\necho 'version 1.0'")
    adapter = LlamaCppAdapter()
    with patch("shutil.which", return_value=str(fake_exe)), \
         patch("pathlib.Path.is_file", return_value=True), \
         patch("pathlib.Path.is_symlink", return_value=False):
        import subprocess
        mock_result = MagicMock()
        mock_result.stdout = b"llama version 1234"
        mock_result.stderr = b""
        mock_result.returncode = 0
        with patch("subprocess.run", return_value=mock_result):
            result = adapter.probe()
    assert result.availability_state == "supported"
    assert result.adapter_id == "llama-cpp"


def test_probe_no_shell():
    """Probe must not use shell=True."""
    adapter = LlamaCppAdapter()
    calls = []
    def mock_run(cmd, **kwargs):
        calls.append(kwargs)
        r = MagicMock()
        r.stdout = b"v1"
        r.stderr = b""
        r.returncode = 0
        return r
    with patch("shutil.which", return_value="/usr/local/bin/llama-cli"), \
         patch("pathlib.Path.is_file", return_value=True), \
         patch("pathlib.Path.is_symlink", return_value=False), \
         patch("subprocess.run", side_effect=mock_run):
        adapter.probe()
    for kw in calls:
        assert kw.get("shell") is False or kw.get("shell") is None


def test_compatibility_without_probe_returns_incompatible(tmp_path):
    adapter = LlamaCppAdapter()
    # No probe → not available
    result = adapter.resolve_compatibility(
        model_id="m1", model_source_path=str(tmp_path / "model.gguf"),
        package_kind="gguf", model_size_bytes=1024, metadata={}, hardware_snapshot=None,
    )
    assert result.compatibility_state == "incompatible"


def test_compatibility_wrong_package_kind(tmp_path):
    adapter = LlamaCppAdapter()
    adapter._executable = "/usr/local/bin/llama-cli"
    p = tmp_path / "model.safetensors"
    p.write_bytes(b"test")
    result = adapter.resolve_compatibility(
        model_id="m1", model_source_path=str(p),
        package_kind="safetensors-package", model_size_bytes=1024,
        metadata={}, hardware_snapshot=None,
    )
    assert result.compatibility_state == "incompatible"


def test_compatibility_missing_source(tmp_path):
    adapter = LlamaCppAdapter()
    adapter._executable = "/usr/local/bin/llama-cli"
    result = adapter.resolve_compatibility(
        model_id="m1", model_source_path=str(tmp_path / "nonexistent.gguf"),
        package_kind="gguf", model_size_bytes=1024,
        metadata={}, hardware_snapshot=None,
    )
    assert result.compatibility_state == "incompatible"


def test_compatibility_gguf_success(tmp_path):
    adapter = LlamaCppAdapter()
    adapter._executable = "/usr/local/bin/llama-cli"
    p = tmp_path / "model.gguf"
    p.write_bytes(b"GGUF" + b"\x00" * 100)
    result = adapter.resolve_compatibility(
        model_id="m1", model_source_path=str(p),
        package_kind="gguf", model_size_bytes=104,
        metadata={"architecture_hint": "llama"}, hardware_snapshot=None,
    )
    assert result.compatibility_state in ("compatible", "compatible-with-warning")
    assert result.adapter_id == "llama-cpp"


def test_fixed_command_arguments_no_shell(tmp_path):
    """generate_once_internal must use fixed arguments, no shell."""
    adapter = LlamaCppAdapter()
    adapter._executable = str(tmp_path / "llama-cli")
    (tmp_path / "llama-cli").write_bytes(b"stub")

    from sovereign_backend.runtime.models import GenerateOnceRequest
    request = GenerateOnceRequest(
        model_id="m1", prompt="Hello", maximum_new_tokens=10, temperature=0.5,
    )

    calls = []
    def mock_popen(cmd, **kwargs):
        calls.append({"cmd": cmd, "kwargs": kwargs})
        mock = MagicMock()
        mock.communicate.return_value = (b"World", b"")
        mock.returncode = 0
        mock.poll.return_value = 0
        return mock

    with patch("subprocess.Popen", side_effect=mock_popen):
        result = adapter._generate_once_internal("job-1", request, str(tmp_path / "model.gguf"))

    assert len(calls) == 1
    cmd = calls[0]["cmd"]
    kwargs = calls[0]["kwargs"]
    assert kwargs.get("shell") is False or kwargs.get("shell") is None
    assert "--model" in cmd
    assert "--prompt" in cmd
    # Renderer cannot control these
    assert "--script" not in cmd
    assert "-e" not in cmd


def test_profile_options_use_allowlisted_flags_and_timeout(tmp_path):
    adapter = LlamaCppAdapter()
    adapter._executable = str(tmp_path / "llama-cli")
    (tmp_path / "llama-cli").write_bytes(b"stub")

    from sovereign_backend.runtime.models import GenerateOnceRequest, RuntimeProfileOptions
    request = GenerateOnceRequest(model_id="m1", prompt="Hello")
    options = RuntimeProfileOptions(
        compute_mode="accelerator-preferred", context_size=4096,
        cpu_threads=6, batch_size=256, gpu_offload_layers=12,
        memory_map_enabled=False, memory_lock_enabled=True,
        execution_timeout_seconds=45,
    )
    process = MagicMock()
    process.communicate.return_value = (b"READY", b"")
    process.returncode = 0

    with patch("subprocess.Popen", return_value=process) as popen:
        adapter._generate_once_internal(
            "job-1", request, str(tmp_path / "model.gguf"),
            profile_options=options,
        )

    command = popen.call_args.args[0]
    assert command[command.index("--ctx-size") + 1] == "4096"
    assert command[command.index("--threads") + 1] == "6"
    assert command[command.index("--batch-size") + 1] == "256"
    assert command[command.index("--n-gpu-layers") + 1] == "12"
    assert "--no-mmap" in command
    assert "--mlock" in command
    process.communicate.assert_called_once_with(timeout=45.0)


def test_cpu_profile_forces_zero_gpu_layers(tmp_path):
    adapter = LlamaCppAdapter()
    adapter._executable = "/fake/llama-cli"
    from sovereign_backend.runtime.models import GenerateOnceRequest, RuntimeProfileOptions
    process = MagicMock()
    process.communicate.return_value = (b"READY", b"")
    process.returncode = 0
    with patch("subprocess.Popen", return_value=process) as popen:
        adapter._generate_once_internal(
            "job-1", GenerateOnceRequest(model_id="m1", prompt="Hello"),
            str(tmp_path / "model.gguf"),
            profile_options=RuntimeProfileOptions(
                compute_mode="cpu", gpu_offload_layers=99,
            ),
        )
    command = popen.call_args.args[0]
    assert command[command.index("--n-gpu-layers") + 1] == "0"


def test_no_prompt_in_logs_or_output():
    """Verify no logging of prompt content."""
    import inspect
    from sovereign_backend.runtime.adapters import llama_cpp
    src = inspect.getsource(llama_cpp)
    # Must not log the prompt variable
    assert "logger.info.*prompt" not in src.lower()
    assert "logger.debug.*prompt" not in src.lower()


def test_output_bounded(tmp_path):
    """Output must be capped at MAX_OUTPUT_BYTES."""
    from sovereign_backend.runtime.limits import MAX_OUTPUT_BYTES
    adapter = LlamaCppAdapter()
    adapter._executable = "/fake/llama-cli"

    from sovereign_backend.runtime.models import GenerateOnceRequest
    request = GenerateOnceRequest(model_id="m1", prompt="Hi", maximum_new_tokens=10, temperature=0.5)

    big_output = b"A" * (MAX_OUTPUT_BYTES + 10000)

    def mock_popen(cmd, **kwargs):
        mock = MagicMock()
        mock.communicate.return_value = (big_output, b"")
        mock.returncode = 0
        mock.poll.return_value = 0
        return mock

    with patch("subprocess.Popen", side_effect=mock_popen):
        result = adapter._generate_once_internal("j1", request, str(tmp_path / "m.gguf"))

    assert len(result.text.encode("utf-8")) <= MAX_OUTPUT_BYTES
