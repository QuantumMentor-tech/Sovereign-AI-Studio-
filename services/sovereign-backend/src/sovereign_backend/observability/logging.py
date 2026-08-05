"""
Structured logging setup for the Sovereign backend.
Emits one JSON object per log line to stderr.
The machine-readable startup descriptor uses stdout only.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Any

from sovereign_backend.version import BACKEND_VERSION

__all__ = ["configure_logging", "get_safe_logger"]


class _JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON objects emitted to stderr."""

    def __init__(self, service: str, backend_version: str) -> None:
        super().__init__()
        self._service = service
        self._version = backend_version

    def format(self, record: logging.LogRecord) -> str:  # noqa: A003
        # Build base fields — no query string, no body, no token, no env dump
        entry: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "service": self._service,
            "backend_version": self._version,
            "event": record.getMessage(),
            "pid": os.getpid(),
        }

        # Attach structured extras when present
        for attr in ("request_id", "method", "path", "status_code", "duration_ms", "error_code", "bound_port"):
            val = getattr(record, attr, None)
            if val is not None:
                entry[attr] = val

        if record.exc_info:
            # Log exception type only — no full traceback to clients
            entry["exception_type"] = type(record.exc_info[1]).__name__

        try:
            return json.dumps(entry, ensure_ascii=False)
        except Exception:
            return json.dumps({"level": "ERROR", "event": "log_serialization_failed"})


def configure_logging(level: str = "INFO") -> None:
    """
    Configure the root logger to emit structured JSON to stderr.
    Disables Uvicorn's default access log.
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    formatter = _JsonFormatter(service="sovereign-backend", backend_version=BACKEND_VERSION)

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(numeric_level)

    # Suppress Uvicorn's default access log (we emit safe structured events instead)
    logging.getLogger("uvicorn.access").propagate = False
    logging.getLogger("uvicorn.access").addHandler(logging.NullHandler())

    # Keep uvicorn error log active
    logging.getLogger("uvicorn.error").propagate = True


def get_safe_logger(name: str) -> logging.Logger:
    """Return a logger for the given name."""
    return logging.getLogger(name)
