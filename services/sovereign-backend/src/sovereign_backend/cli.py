"""
Backend CLI using argparse.
Approved commands: serve, doctor, version, print-config.
The auth token is never accepted as a CLI argument.
"""
from __future__ import annotations

import argparse
import sys


def _cmd_serve(args: argparse.Namespace) -> int:
    """Load settings and start the server."""
    try:
        from sovereign_backend.config import load_settings
        settings = load_settings()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    from sovereign_backend.server import run_server
    run_server(settings)
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    """Run diagnostic checks and report results."""
    import importlib
    import socket

    checks: list[tuple[str, bool, str]] = []

    # Python version
    import sys as _sys
    py_ver = _sys.version_info
    py_ok = py_ver >= (3, 14)
    checks.append(("Python >= 3.14", py_ok, _sys.version.split()[0]))

    # Package imports
    for pkg in ("fastapi", "uvicorn", "pydantic"):
        try:
            importlib.import_module(pkg)
            checks.append((f"Import {pkg}", True, "ok"))
        except ImportError as exc:
            checks.append((f"Import {pkg}", False, str(exc)))

    # Loopback socket bind
    sock_ok = False
    sock_port = 0
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", 0))
        _, sock_port = s.getsockname()
        s.close()
        sock_ok = True
    except OSError as exc:
        checks.append(("Loopback socket bind", False, str(exc)))
    if sock_ok:
        checks.append(("Loopback socket bind", True, f"ephemeral port {sock_port}"))
        checks.append(("Ephemeral port assignment", True, str(sock_port)))

    # Configuration / token
    import os
    token_raw = os.environ.get("SOVEREIGN_BACKEND_AUTH_TOKEN", "")
    token_present = len(token_raw) >= 32
    checks.append((
        "Auth token (SOVEREIGN_BACKEND_AUTH_TOKEN)",
        token_present,
        "present" if token_present else "MISSING or too short",
    ))

    # Config validity
    if token_present:
        try:
            from sovereign_backend.config import load_settings
            settings = load_settings()
            checks.append(("Configuration valid", True, f"host={settings.host} port={settings.port}"))
            checks.append(("API docs policy", not settings.enable_api_docs, f"enabled={settings.enable_api_docs}"))
            checks.append(("Request size limit", True, f"{settings.max_request_bytes} bytes"))
        except Exception as exc:
            checks.append(("Configuration valid", False, str(exc)))

    # Protocol versions
    from sovereign_backend.version import API_PROTOCOL_VERSION, STARTUP_PROTOCOL_VERSION
    checks.append(("Startup protocol version", True, STARTUP_PROTOCOL_VERSION))
    checks.append(("API protocol version", True, API_PROTOCOL_VERSION))

    # Print results
    all_pass = True
    for name, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_pass = False
        print(f"  [{status}] {name}: {detail}")

    if not all_pass:
        print("\nDoctor: one or more checks failed.", file=sys.stderr)
        return 1

    print("\nDoctor: all checks passed.")
    return 0


def _cmd_version(args: argparse.Namespace) -> int:
    """Print version information."""
    from sovereign_backend.version import API_PROTOCOL_VERSION, BACKEND_VERSION, STARTUP_PROTOCOL_VERSION
    import sys as _sys
    print(f"Backend version:           {BACKEND_VERSION}")
    print(f"API protocol version:      {API_PROTOCOL_VERSION}")
    print(f"Startup protocol version:  {STARTUP_PROTOCOL_VERSION}")
    print(f"Python version:            {_sys.version.split()[0]}")
    return 0


def _cmd_print_config(args: argparse.Namespace) -> int:
    """Print effective configuration with secrets redacted."""
    try:
        from sovereign_backend.config import load_settings
        settings = load_settings()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    print(f"host:                    {settings.host}")
    print(f"port:                    {settings.port}")
    print(f"auth_token:              [configured]")  # never print value
    print(f"log_level:               {settings.log_level}")
    print(f"enable_api_docs:         {settings.enable_api_docs}")
    print(f"max_request_bytes:       {settings.max_request_bytes}")
    print(f"startup_timeout_seconds: {settings.startup_timeout_seconds}")
    print(f"shutdown_timeout_seconds:{settings.shutdown_timeout_seconds}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="sovereign-backend",
        description="Sovereign AI Studio backend service CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # serve
    serve_p = sub.add_parser("serve", help="Start the backend service")
    serve_p.set_defaults(func=_cmd_serve)

    # doctor
    doctor_p = sub.add_parser("doctor", help="Run diagnostic checks")
    doctor_p.set_defaults(func=_cmd_doctor)

    # version
    version_p = sub.add_parser("version", help="Print version information")
    version_p.set_defaults(func=_cmd_version)

    # print-config
    config_p = sub.add_parser("print-config", help="Print redacted effective configuration")
    config_p.set_defaults(func=_cmd_print_config)

    # NOTE: --auth-token, --api-key, --password are intentionally absent

    args = parser.parse_args()
    exit_code = args.func(args)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
