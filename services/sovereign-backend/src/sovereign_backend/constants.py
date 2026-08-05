"""
Stable service constants.
These values are part of the public protocol and must not change without a version bump.
"""

from sovereign_backend.version import (
    API_PROTOCOL_VERSION,
    STARTUP_PROTOCOL_VERSION,
    BACKEND_VERSION,
)

__all__ = [
    "SERVICE_NAME",
    "PACKAGE_NAME",
    "API_PREFIX",
    "LIVENESS_PATH",
    "READINESS_PATH",
    "RUNTIME_METADATA_PATH",
    "AUTH_HEADER",
    "REQUEST_ID_HEADER",
    "STARTUP_DESCRIPTOR_PREFIX",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "MAX_REQUEST_BYTES_DEFAULT",
    "API_PROTOCOL_VERSION",
    "STARTUP_PROTOCOL_VERSION",
    "BACKEND_VERSION",
]

# --- Service identity --------------------------------------------------------

SERVICE_NAME: str = "sovereign-backend"
PACKAGE_NAME: str = "sovereign_backend"

# --- API paths ---------------------------------------------------------------

API_PREFIX: str = "/api/v1"
LIVENESS_PATH: str = "/-/live"
READINESS_PATH: str = f"{API_PREFIX}/health/ready"
RUNTIME_METADATA_PATH: str = f"{API_PREFIX}/meta/runtime"

# --- HTTP headers ------------------------------------------------------------

AUTH_HEADER: str = "Authorization"
REQUEST_ID_HEADER: str = "X-Request-ID"

# --- Startup protocol --------------------------------------------------------

STARTUP_DESCRIPTOR_PREFIX: str = "SOVEREIGN_BACKEND_READY"

# --- Network defaults --------------------------------------------------------

DEFAULT_HOST: str = "127.0.0.1"
DEFAULT_PORT: int = 0  # OS-assigned ephemeral port

# --- Request limits ----------------------------------------------------------

MAX_REQUEST_BYTES_DEFAULT: int = 1_048_576  # 1 MiB
