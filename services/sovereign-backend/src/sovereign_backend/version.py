"""
Backend and protocol version constants.
Do not derive version from Git at runtime.
"""

# Backend service version
BACKEND_VERSION: str = "0.1.0"

# API protocol version — increments when the API contract changes
API_PROTOCOL_VERSION: str = "1.0"

# Startup descriptor protocol version — increments when the stdout format changes
STARTUP_PROTOCOL_VERSION: str = "1.0"
