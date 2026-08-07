"""
Strict environment configuration using Pydantic.
Loads SOVEREIGN_BACKEND_* variables from os.environ explicitly.
No pydantic-settings. No dotenv.
"""
from __future__ import annotations

import os
import re
from typing import Annotated, Literal

from pydantic import BaseModel, Field, SecretStr, field_validator, model_validator

from sovereign_backend.constants import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    MAX_REQUEST_BYTES_DEFAULT,
)

__all__ = ["BackendSettings", "load_settings"]

# Allowed log levels
_VALID_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})

# Token validation
_TOKEN_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_TOKEN_MIN_LENGTH = 32


class BackendSettings(BaseModel):
    """
    Validated configuration for the backend service.
    All fields are loaded from environment variables explicitly.
    The auth token is stored as SecretStr and never serialised.
    """

    model_config = {"frozen": True}

    host: str = Field(default=DEFAULT_HOST, description="Bind host — must be 127.0.0.1")
    port: int = Field(default=DEFAULT_PORT, ge=0, le=65535, description="Bind port (0 = ephemeral)")
    auth_token: SecretStr = Field(description="Bearer authentication token (required)")
    log_level: str = Field(default="INFO", description="Logging level")
    enable_api_docs: bool = Field(default=False, description="Enable Swagger/ReDoc (dev only)")
    max_request_bytes: int = Field(
        default=MAX_REQUEST_BYTES_DEFAULT,
        gt=0,
        description="Maximum allowed request body size in bytes",
    )
    startup_timeout_seconds: int = Field(default=20, gt=0, description="Server startup timeout")
    shutdown_timeout_seconds: int = Field(default=10, gt=0, description="Server shutdown timeout")
    # Step 25: database configuration (injected via child environment from Electron main)
    data_dir: str | None = Field(default=None, description="Trusted data directory (supplied by Electron main, not renderer)")
    auto_apply_migrations: bool = Field(default=False, description="Auto-apply existing-database migrations on startup")
    sqlite_busy_timeout_ms: int = Field(default=5000, ge=1000, description="SQLite busy timeout in milliseconds")

    @field_validator("host")
    @classmethod
    def host_must_be_loopback(cls, v: str) -> str:
        if v != "127.0.0.1":
            raise ValueError(
                f"Host must be exactly '127.0.0.1' for loopback-only operation. Got: {v!r}"
            )
        return v

    @field_validator("log_level")
    @classmethod
    def log_level_must_be_valid(cls, v: str) -> str:
        upper = v.upper()
        if upper not in _VALID_LOG_LEVELS:
            raise ValueError(f"Invalid log level: {v!r}. Must be one of {sorted(_VALID_LOG_LEVELS)}")
        return upper

    @field_validator("auth_token", mode="before")
    @classmethod
    def validate_token(cls, v: object) -> object:
        if isinstance(v, SecretStr):
            raw = v.get_secret_value()
        elif isinstance(v, str):
            raw = v
        else:
            raise ValueError("auth_token must be a string")

        # Reject surrounding whitespace
        if raw != raw.strip():
            raise ValueError("Authentication token must not have surrounding whitespace")

        # Reject newlines and control characters
        if _TOKEN_CONTROL_RE.search(raw):
            raise ValueError("Authentication token must not contain control characters or newlines")

        # Minimum length
        if len(raw) < _TOKEN_MIN_LENGTH:
            raise ValueError(
                f"Authentication token must be at least {_TOKEN_MIN_LENGTH} characters"
            )

        return v


def load_settings(environ: dict[str, str] | None = None) -> BackendSettings:
    """
    Load BackendSettings from environment variables.
    Reads SOVEREIGN_BACKEND_* keys explicitly.
    Removes the token from os.environ after loading where safely possible.
    """
    env = environ if environ is not None else dict(os.environ)

    def _get(key: str, default: str | None = None) -> str | None:
        return env.get(f"SOVEREIGN_BACKEND_{key}", default)

    token_value = _get("AUTH_TOKEN")
    if token_value is None:
        raise ValueError(
            "SOVEREIGN_BACKEND_AUTH_TOKEN is required but not set. "
            "Set this environment variable before starting the service."
        )

    settings = BackendSettings(
        host=_get("HOST", DEFAULT_HOST),
        port=int(_get("PORT", str(DEFAULT_PORT))),
        auth_token=SecretStr(token_value),
        log_level=_get("LOG_LEVEL", "INFO"),
        enable_api_docs=_get("ENABLE_API_DOCS", "false").lower() in ("1", "true", "yes"),
        max_request_bytes=int(_get("MAX_REQUEST_BYTES", str(MAX_REQUEST_BYTES_DEFAULT))),
        startup_timeout_seconds=int(_get("STARTUP_TIMEOUT_SECONDS", "20")),
        shutdown_timeout_seconds=int(_get("SHUTDOWN_TIMEOUT_SECONDS", "10")),
        data_dir=_get("DATA_DIR"),
        auto_apply_migrations=_get("AUTO_APPLY_MIGRATIONS", "false").lower() in ("1", "true", "yes"),
        sqlite_busy_timeout_ms=int(_get("SQLITE_BUSY_TIMEOUT_MS", "5000")),
    )

    # Remove the token from os.environ after successful loading
    # so it is not accessible through os.environ later in the process
    if environ is None:
        os.environ.pop("SOVEREIGN_BACKEND_AUTH_TOKEN", None)

    return settings
