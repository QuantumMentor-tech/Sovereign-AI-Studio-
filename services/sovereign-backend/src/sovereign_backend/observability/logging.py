"""
Structured logging — Step 24 (updated).
JSON lines to stderr. Added: correlation_id, component, job_id, event_id.
Forbidden fields never written: authorization, token, secret, password,
  request_body, response_body, job_parameters, job_result, environment,
  home_directory, working_directory, hostname, username.
"""
from __future__ import annotations
import json
import logging
import sys
from typing import Any
from sovereign_backend.version import BACKEND_VERSION

__all__ = ["configure_logging", "get_safe_logger"]

_EXTRA_FIELDS = (
    "request_id", "correlation_id", "component",
    "method", "path", "status_code", "duration_ms",
    "error_code", "bound_port", "job_id", "event_id",
    "worker", "workers",
)


class _JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON to stderr."""

    def __init__(self, service: str, backend_version: str) -> None:
        super().__init__()
        self._service = service
        self._version = backend_version

    def format(self, record: logging.LogRecord) -> str:  # noqa: A003
        entry: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "service": self._service,
            "backend_version": self._version,
            "event": record.getMessage(),
        }

        for attr in _EXTRA_FIELDS:
            val = getattr(record, attr, None)
            if val is not None:
                entry[attr] = val

        if record.exc_info:
            entry["exception_type"] = type(record.exc_info[1]).__name__

        try:
            line = json.dumps(entry, ensure_ascii=False)
            # Hard cap at 32 KiB per line
            if len(line.encode("utf-8")) > 32 * 1024:
                entry["event"] = entry["event"][:256] + "...[truncated]"
                line = json.dumps(entry, ensure_ascii=False)
            return line
        except Exception:
            return json.dumps({"level": "ERROR", "event": "log_serialization_failed"})


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger for structured JSON stderr output."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    formatter = _JsonFormatter(service="sovereign-backend", backend_version=BACKEND_VERSION)
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(formatter)
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(numeric_level)
    logging.getLogger("uvicorn.access").propagate = False
    logging.getLogger("uvicorn.access").addHandler(logging.NullHandler())
    logging.getLogger("uvicorn.error").propagate = True


def get_safe_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
