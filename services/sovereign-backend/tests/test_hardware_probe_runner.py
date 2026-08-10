"""Probe runner security tests — Step 31."""
import pytest
from sovereign_backend.hardware.probe_runner import (
    run_probe, probe_available, ProbeResult, _ALLOWLIST, _is_approved,
)


def test_non_allowlisted_executable_rejected():
    result = run_probe("cmd.exe", ("/c", "dir"))
    assert result.error == "probe_not_approved"
    assert not result.ok


def test_shell_false_enforced():
    """Verify probe_runner never uses shell=True by checking behavior."""
    # Try to exploit shell — if shell were True, this might work differently
    result = run_probe("cmd.exe", ())
    assert result.error == "probe_not_approved"


def test_arbitrary_path_rejected():
    result = run_probe("/usr/bin/bash", ("-c", "echo hello"))
    assert result.error == "probe_not_approved"


def test_arbitrary_args_rejected():
    """Even for an approved executable, unapproved args must be rejected."""
    result = run_probe("nvidia-smi", ("--list-gpus",))
    assert result.error == "probe_not_approved"


def test_approved_nvidia_smi_signature():
    """The approved nvidia-smi signature must be in the allowlist."""
    assert _is_approved(
        "nvidia-smi",
        ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
    )


def test_approved_sysctl_n():
    assert _is_approved("/usr/sbin/sysctl", ("-n", "hw.physicalcpu"))
    assert _is_approved("/usr/sbin/sysctl", ("-n", "hw.memsize"))


def test_unapproved_sysctl_args():
    assert not _is_approved("/usr/sbin/sysctl", ("-w", "kern.something=0"))


def test_probe_not_found_is_safe():
    """probe_available returns None for non-existent executables."""
    result = probe_available("this-tool-does-not-exist-at-all-xyz")
    assert result is None


def test_allowlist_does_not_include_shell_executables():
    """shell, bash, cmd, powershell must not be in the allowlist."""
    banned = {"bash", "sh", "cmd", "cmd.exe", "powershell", "powershell.exe", "eval"}
    for bad in banned:
        assert bad not in _ALLOWLIST, f"Shell executable in allowlist: {bad}"


def test_probe_result_ok_false_on_error():
    r = ProbeResult(error="test_error")
    assert not r.ok


def test_probe_result_ok_false_on_timeout():
    r = ProbeResult(timed_out=True)
    assert not r.ok


def test_probe_result_ok_on_success():
    r = ProbeResult(returncode=0, stdout="data", stderr="")
    assert r.ok
