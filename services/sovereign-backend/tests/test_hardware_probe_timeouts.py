"""Probe timeout and security tests — Step 31."""
import pytest
from unittest.mock import patch, MagicMock
from sovereign_backend.hardware.probe_runner import run_probe, ProbeResult, _ALLOWLIST, _is_approved


def test_timeout_result_marked():
    """Timed-out probes must return ProbeResult with timed_out=True."""
    import subprocess
    with patch("sovereign_backend.hardware.probe_runner.subprocess.run",
               side_effect=subprocess.TimeoutExpired(["nvidia-smi"], 2)):
        result = run_probe(
            "nvidia-smi",
            ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
        )
    assert result.timed_out is True
    assert not result.ok


def test_timeout_does_not_raise():
    """Timeout must never propagate as an exception."""
    import subprocess
    with patch("sovereign_backend.hardware.probe_runner.subprocess.run",
               side_effect=subprocess.TimeoutExpired(["nvidia-smi"], 2)):
        try:
            result = run_probe(
                "nvidia-smi",
                ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
            )
        except Exception as e:
            pytest.fail(f"probe_runner raised exception on timeout: {e}")


def test_permission_error_nonfatal():
    """PermissionError must be caught and returned as ProbeResult."""
    with patch("sovereign_backend.hardware.probe_runner.subprocess.run",
               side_effect=PermissionError("denied")):
        result = run_probe(
            "nvidia-smi",
            ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
        )
    assert result.error is not None
    assert not result.ok


def test_file_not_found_nonfatal():
    """FileNotFoundError must be caught."""
    with patch("sovereign_backend.hardware.probe_runner.subprocess.run",
               side_effect=FileNotFoundError("not found")):
        result = run_probe(
            "nvidia-smi",
            ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
        )
    assert result.error == "probe_not_found"
    assert not result.ok


def test_non_approved_probe_never_runs():
    """Unapproved probe must not reach subprocess.run."""
    called = []

    def mock_run(*args, **kwargs):
        called.append(args)
        return MagicMock(returncode=0, stdout=b"", stderr=b"")

    with patch("sovereign_backend.hardware.probe_runner.subprocess.run", side_effect=mock_run):
        run_probe("bash", ("-c", "echo hello"))

    assert len(called) == 0, "subprocess.run was called for non-approved probe"
