"""
sovereign_backend — Sovereign AI Studio local Python backend service.
Importing this package has no side effects.
No server is started. No socket is bound. No settings are loaded.
"""
from sovereign_backend.version import BACKEND_VERSION

__version__ = BACKEND_VERSION
__all__ = ["__version__"]
