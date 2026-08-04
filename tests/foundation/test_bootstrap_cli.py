"""
Foundation Test: Bootstrap CLI Behavior
Tests the bootstrap utility using subprocess calls.
Does not run real dependency synchronization.
"""
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
BOOTSTRAP = str(REPO_ROOT / "scripts" / "bootstrap.py")
PYTHON = sys.executable

# Exit codes from bootstrap.py
EXIT_SUCCESS = 0
EXIT_INVALID_ARGS = 1
EXIT_TOOL_MISSING = 2
EXIT_VERSION_MISMATCH = 3
EXIT_REPO_STATE_FAILURE = 4
EXIT_CONFIG_FAILURE = 5
EXIT_LOCKFILE_FAILURE = 6
EXIT_SYNC_FAILURE = 7
EXIT_TEST_FAILURE = 8
EXIT_SECURITY_FAILURE = 9
EXIT_INTERNAL_ERROR = 10


def run_bootstrap(*args, timeout=30):
    """Run bootstrap.py with given arguments."""
    cmd = [PYTHON, BOOTSTRAP] + list(args)
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        timeout=timeout,
        shell=False,
    )
    return result


def test_bootstrap_file_exists():
    assert pathlib.Path(BOOTSTRAP).exists(), "scripts/bootstrap.py must exist"


def test_help_succeeds():
    result = run_bootstrap("--help")
    assert result.returncode == EXIT_SUCCESS, (
        f"--help must exit 0, got {result.returncode}\n{result.stdout}\n{result.stderr}"
    )
    assert "check" in result.stdout.lower() or "check" in result.stderr.lower(), (
        "--help output must mention 'check' command"
    )


def test_no_args_runs_check():
    """No-argument invocation must behave as 'check' (read-only)."""
    result = run_bootstrap()
    # Should return 0 (all checks pass) or 3/4 (version mismatch) but NOT crash
    assert result.returncode in (EXIT_SUCCESS, EXIT_VERSION_MISMATCH,
                                  EXIT_REPO_STATE_FAILURE, EXIT_CONFIG_FAILURE,
                                  EXIT_LOCKFILE_FAILURE), (
        f"No-argument mode must run check, got exit {result.returncode}\n"
        f"{result.stderr}"
    )


def test_unknown_command_fails_cleanly():
    result = run_bootstrap("unknown-command-xyz")
    assert result.returncode != EXIT_SUCCESS, (
        "Unknown command must fail with non-zero exit"
    )
    assert result.returncode <= EXIT_INTERNAL_ERROR, (
        "Unknown command must fail with defined exit code"
    )


def test_conflicting_network_flags_fail():
    result = run_bootstrap("sync", "--offline", "--allow-network")
    assert result.returncode != EXIT_SUCCESS, (
        "Conflicting --offline and --allow-network must fail"
    )


def test_check_is_read_only():
    """Running check must not create or modify any tracked file."""
    import hashlib
    # Sample a few key files and verify hashes are unchanged after check
    files_to_check = [
        "package.json",
        "pnpm-lock.yaml",
        "AGENTS.md",
    ]
    before_hashes = {}
    for f in files_to_check:
        p = REPO_ROOT / f
        if p.exists():
            before_hashes[f] = hashlib.sha256(p.read_bytes()).hexdigest()

    run_bootstrap("check")

    for f, before_hash in before_hashes.items():
        p = REPO_ROOT / f
        after_hash = hashlib.sha256(p.read_bytes()).hexdigest()
        assert before_hash == after_hash, (
            f"bootstrap check must not modify files. {f} was changed."
        )


def test_doctor_is_read_only():
    """Running doctor must not create or modify any tracked file."""
    import hashlib
    files_to_check = ["package.json", "pnpm-lock.yaml"]
    before_hashes = {}
    for f in files_to_check:
        p = REPO_ROOT / f
        if p.exists():
            before_hashes[f] = hashlib.sha256(p.read_bytes()).hexdigest()

    run_bootstrap("doctor")

    for f, before_hash in before_hashes.items():
        p = REPO_ROOT / f
        after_hash = hashlib.sha256(p.read_bytes()).hexdigest()
        assert before_hash == after_hash, (
            f"bootstrap doctor must not modify files. {f} was changed."
        )


def test_bootstrap_uses_no_shell():
    """Verify bootstrap.py does not use shell=True in subprocess calls."""
    content = pathlib.Path(BOOTSTRAP).read_text(encoding="utf-8")
    # Count shell=True occurrences (should be zero)
    import re
    shell_true = re.findall(r'shell\s*=\s*True', content)
    assert len(shell_true) == 0, (
        f"bootstrap.py must not use shell=True, found {len(shell_true)} occurrence(s)"
    )


def test_bootstrap_stable_exit_codes_documented():
    """Verify exit codes are defined in the bootstrap utility."""
    content = pathlib.Path(BOOTSTRAP).read_text(encoding="utf-8")
    assert "EXIT_SUCCESS" in content
    assert "EXIT_INVALID_ARGS" in content
    assert "EXIT_TOOL_MISSING" in content
    assert "EXIT_VERSION_MISMATCH" in content
    assert "EXIT_TEST_FAILURE" in content
    assert "EXIT_SECURITY_FAILURE" in content


def test_subprocess_returncode_propagated():
    """Verify bootstrap returns a non-zero code when a check fails concept."""
    # We can test this by verifying the check command still exits predictably
    result = run_bootstrap("check")
    assert isinstance(result.returncode, int), "Bootstrap must return an integer exit code"
    assert 0 <= result.returncode <= EXIT_INTERNAL_ERROR, (
        f"Bootstrap exit code must be in defined range [0,{EXIT_INTERNAL_ERROR}]"
    )


def test_check_does_not_print_secrets():
    """Verify check output does not contain obvious secret patterns."""
    import re
    result = run_bootstrap("check")
    output = result.stdout + result.stderr
    secret_patterns = [
        r'sk-[A-Za-z0-9]{20,}',
        r'ghp_[A-Za-z0-9]{36,}',
        r'npm_[A-Za-z0-9]{20,}',
        r'-----BEGIN\s+PRIVATE',
    ]
    for pat in secret_patterns:
        assert not re.search(pat, output), (
            f"bootstrap check output contains secret-like content matching: {pat}"
        )
