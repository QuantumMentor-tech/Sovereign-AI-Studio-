"""
Session-only in-memory credential store for external providers — Step 38.
Never persists credentials to SQLite, never logs them, and never returns them via API.
Persistent credential security belongs to Step 43.
"""
from __future__ import annotations
import threading
from typing import Optional

__all__ = ["SessionCredentialStore"]


class SessionCredentialStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._credentials: dict[str, str] = {}

    def set_credential(self, provider_id: str, secret: str) -> None:
        cleaned = secret.strip()
        if not cleaned or len(cleaned) > 4096:
            raise ValueError("Invalid credential length.")
        if any(ord(c) < 32 for c in cleaned):
            raise ValueError("Credential contains invalid control characters.")
        with self._lock:
            self._credentials[provider_id] = cleaned

    def get_credential(self, provider_id: str) -> Optional[str]:
        with self._lock:
            return self._credentials.get(provider_id)

    def has_credential(self, provider_id: str) -> bool:
        with self._lock:
            return provider_id in self._credentials

    def clear_credential(self, provider_id: str) -> None:
        with self._lock:
            self._credentials.pop(provider_id, None)

    def clear_all(self) -> None:
        with self._lock:
            self._credentials.clear()
