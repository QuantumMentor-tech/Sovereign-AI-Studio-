"""Re-exports of FastAPI dependencies for route use."""
from sovereign_backend.security.authentication import AuthenticatedClient, require_auth

__all__ = ["AuthenticatedClient", "require_auth"]
