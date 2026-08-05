"""Tests for the CLI commands."""
import subprocess
import sys
import os
import pytest


def run_cli(*args, env=None, token=None):
    """Run the CLI via python -m sovereign_backend."""
    # Start with minimal safe env — only pass explicitly needed keys
    e = {}
    # Preserve essential PATH-like variables for subprocess to find Python
    for key in ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP",
                "PYTHONPATH", "PYTHONHOME", "HOME", "USER", "USERNAME"):
        if key in os.environ:
            e[key] = os.environ[key]
    if token:
        e["SOVEREIGN_BACKEND_AUTH_TOKEN"] = token
    if env:
        e.update(env)
    result = subprocess.run(
        [sys.executable, "-m", "sovereign_backend"] + list(args),
        capture_output=True,
        text=True,
        env=e,
    )
    return result


def test_version_command():
    r = run_cli("version")
    assert r.returncode == 0
    assert "0.1.0" in r.stdout
    assert "Backend version" in r.stdout


def test_version_shows_protocol_versions():
    r = run_cli("version")
    assert "API protocol version" in r.stdout
    assert "Startup protocol version" in r.stdout


def test_version_no_token_output():
    r = run_cli("version")
    # Version should not need a token and should not output one
    assert "token" not in r.stdout.lower()


def test_help_works():
    r = run_cli("--help")
    assert r.returncode == 0
    assert "sovereign-backend" in r.stdout.lower() or "usage" in r.stdout.lower()


def test_serve_command_exists():
    r = run_cli("--help")
    assert "serve" in r.stdout


def test_doctor_command_exists():
    r = run_cli("--help")
    assert "doctor" in r.stdout


def test_print_config_command_exists():
    r = run_cli("--help")
    assert "print-config" in r.stdout


def test_no_auth_token_cli_option():
    r = run_cli("--help")
    assert "--auth-token" not in r.stdout
    assert "--api-key" not in r.stdout
    assert "--password" not in r.stdout


def test_doctor_missing_token_fails():
    # Pass an explicit env without the token key
    r = run_cli("doctor", env={})  # no token in env
    assert r.returncode != 0
    assert "MISSING" in r.stdout or "token" in r.stdout.lower()


def test_doctor_with_valid_token_passes():
    import secrets
    token = secrets.token_hex(32)
    r = run_cli("doctor", token=token)
    assert r.returncode == 0


def test_print_config_redacts_token():
    import secrets
    token = secrets.token_hex(32)
    r = run_cli("print-config", token=token)
    assert r.returncode == 0
    assert token not in r.stdout
    assert "[configured]" in r.stdout


def test_no_environment_dump_in_version():
    r = run_cli("version")
    assert "PATH=" not in r.stdout
    assert "PYTHONPATH=" not in r.stdout
