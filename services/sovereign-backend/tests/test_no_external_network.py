"""
Verify that the backend application does not make external network calls at startup
and has no configured external URLs in the codebase.
"""
import ast
import pathlib
import pytest
import re

BACKEND_SRC = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"

FORBIDDEN_URL_PATTERNS = [
    re.compile(r"https?://(?!127\.0\.0\.1)"),  # any non-loopback HTTP URL
    re.compile(r"0\.0\.0\.0"),                 # wildcard bind
    re.compile(r"openai\.com"),
    re.compile(r"anthropic\.com"),
    re.compile(r"googleapis\.com"),
    re.compile(r"huggingface\.co"),
    re.compile(r"amazonaws\.com"),
    re.compile(r"sentry\.io"),
    re.compile(r"analytics"),
    re.compile(r"telemetry"),
]


def collect_py_files(base):
    return list(base.rglob("*.py"))


@pytest.mark.parametrize("py_file", collect_py_files(BACKEND_SRC))
def test_no_external_urls(py_file: pathlib.Path):
    source = py_file.read_text(encoding="utf-8")
    rel = py_file.relative_to(BACKEND_SRC).as_posix()
    # Phase 7: approved provider transport modules may declare their official HTTPS origin.
    is_approved_provider_transport = rel in {
        "providers/openai/transport.py",
        "providers/anthropic/transport.py",
        "providers/gemini/transport.py",
        "providers/deepseek/transport.py",
    }
    for pattern in FORBIDDEN_URL_PATTERNS:
        if is_approved_provider_transport and pattern.pattern in (
            r"https?://(?!127\.0\.0\.1)",
            r"openai\.com",
            r"anthropic\.com",
            r"googleapis\.com",
        ):
            continue
        matches = pattern.findall(source)
        assert not matches, (
            f"{py_file.name} contains forbidden URL/pattern: {matches}"
        )


def test_app_startup_does_not_make_network_calls():
    """Importing the app and creating it should not trigger network calls."""
    import socket
    original_connect = socket.socket.connect

    calls = []

    def mock_connect(self, address):
        host = address[0] if isinstance(address, tuple) else str(address)
        if host not in ("127.0.0.1", "::1", "localhost"):
            calls.append(address)
        return original_connect(self, address)

    socket.socket.connect = mock_connect
    try:
        from pydantic import SecretStr
        from sovereign_backend.config import BackendSettings
        from sovereign_backend.app import create_app
        settings = BackendSettings(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
        _app = create_app(settings)
    finally:
        socket.socket.connect = original_connect

    assert calls == [], f"Unexpected external network calls during app creation: {calls}"
