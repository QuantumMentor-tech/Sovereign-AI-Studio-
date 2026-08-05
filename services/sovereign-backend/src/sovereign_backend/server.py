"""
Uvicorn server runner with pre-bound socket and startup descriptor.
Binds to 127.0.0.1. Supports port 0 for ephemeral assignment.
Emits a machine-readable readiness descriptor to stdout after startup.
All logs remain on stderr.
"""
from __future__ import annotations

import json
import logging
import os
import signal
import socket
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sovereign_backend.config import BackendSettings

logger = logging.getLogger(__name__)

__all__ = ["run_server"]


def _bind_socket(host: str, port: int) -> socket.socket:
    """
    Bind a TCP socket to the given host:port.
    Raises OSError on failure.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((host, port))
    except OSError:
        sock.close()
        raise
    return sock


def _emit_ready_descriptor(
    host: str,
    port: int,
    pid: int,
    backend_version: str,
    api_protocol_version: str,
    startup_protocol_version: str,
) -> None:
    """
    Emit the machine-readable startup descriptor to stdout.
    No token. No environment. No private paths.
    Flushed immediately so consumers can parse it.
    """
    from sovereign_backend.constants import STARTUP_DESCRIPTOR_PREFIX

    descriptor = {
        "startup_protocol_version": startup_protocol_version,
        "service": "sovereign-backend",
        "host": host,
        "port": port,
        "pid": pid,
        "backend_version": backend_version,
        "api_protocol_version": api_protocol_version,
    }
    line = f"{STARTUP_DESCRIPTOR_PREFIX} {json.dumps(descriptor, separators=(',', ':'))}"
    print(line, flush=True)  # stdout — separate from all log output


def run_server(settings: "BackendSettings") -> None:
    """
    Build and start the Uvicorn server.
    Pre-binds the socket, reads the actual port, then starts Uvicorn.
    """
    import uvicorn

    from sovereign_backend.app import create_app
    from sovereign_backend.observability.logging import configure_logging
    from sovereign_backend.security.network_policy import validate_bind_host
    from sovereign_backend.version import (
        API_PROTOCOL_VERSION,
        BACKEND_VERSION,
        STARTUP_PROTOCOL_VERSION,
    )

    configure_logging(settings.log_level)

    # Validate host before attempting bind
    try:
        validate_bind_host(settings.host)
    except ValueError as exc:
        logger.error('{"event": "startup_refused", "reason": "invalid_host"}')
        print(f"ERROR: {exc}", file=sys.stderr, flush=True)
        sys.exit(1)

    # Pre-bind the socket — this assigns the actual port when port=0
    try:
        sock = _bind_socket(settings.host, settings.port)
    except OSError as exc:
        logger.error('{"event": "socket_bind_failed", "error": "%s"}', str(exc))
        print(f"ERROR: socket bind failed: {exc}", file=sys.stderr, flush=True)
        sys.exit(1)

    actual_host, actual_port = sock.getsockname()

    # Create the application
    app = create_app(settings)

    # Patch state with actual bound address so lifecycle/routes can use it
    app.state.service_state.bound_host = actual_host
    app.state.service_state.bound_port = actual_port
    app.state.service_state.mark_ready(actual_host, actual_port)

    # Emit readiness descriptor to stdout before Uvicorn starts accepting
    _emit_ready_descriptor(
        host=actual_host,
        port=actual_port,
        pid=os.getpid(),
        backend_version=BACKEND_VERSION,
        api_protocol_version=API_PROTOCOL_VERSION,
        startup_protocol_version=STARTUP_PROTOCOL_VERSION,
    )

    config = uvicorn.Config(
        app=app,
        host=actual_host,
        port=actual_port,
        log_level="warning",       # Uvicorn internal level — our middleware handles access log
        access_log=False,          # Disable Uvicorn's default access log
        timeout_graceful_shutdown=settings.shutdown_timeout_seconds,
    )
    server = uvicorn.Server(config)

    try:
        sock.close()  # Release pre-bound socket before Uvicorn binds to the same port
        server.run()
    except KeyboardInterrupt:
        pass
