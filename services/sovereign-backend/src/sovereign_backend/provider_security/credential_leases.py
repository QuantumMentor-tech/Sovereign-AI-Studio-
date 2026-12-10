"""
Opaque credential activation lease tracking (Step 43).
Leases bind a temporary activation handle to one provider_id and expire automatically.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import threading
import uuid

from sovereign_backend.provider_security.models import (
    CredentialLeaseRecord,
    DEFAULT_LEASE_TTL_SECONDS,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat()


@dataclass(slots=True)
class _LeaseEntry:
    record: CredentialLeaseRecord
    secret_value: str
    expires_at_dt: datetime


class CredentialLeaseManager:
    """In-memory lease registry with strict TTL and provider binding."""

    def __init__(self, default_ttl_seconds: int = DEFAULT_LEASE_TTL_SECONDS) -> None:
        self._lock = threading.RLock()
        self._default_ttl_seconds = max(60, min(default_ttl_seconds, 3600))
        self._leases: dict[str, _LeaseEntry] = {}

    def activate(
        self,
        *,
        credential_id: str,
        provider_id: str,
        secret_value: str,
        ttl_seconds: int | None = None,
    ) -> CredentialLeaseRecord:
        if not secret_value or not secret_value.strip():
            raise ValueError("Secret value must not be empty.")
        ttl = self._default_ttl_seconds if ttl_seconds is None else max(30, min(ttl_seconds, 3600))
        now = _utc_now()
        expires = now + timedelta(seconds=ttl)
        lease_id = f"lease-{uuid.uuid4().hex}"
        record = CredentialLeaseRecord(
            lease_id=lease_id,
            credential_id=credential_id,
            provider_id=provider_id,
            issued_at=_iso(now),
            expires_at=_iso(expires),
            revoked=False,
        )
        with self._lock:
            self._prune_expired_locked(now)
            # Replace any prior active lease for the same credential_id
            stale = [
                lid
                for lid, entry in self._leases.items()
                if entry.record.credential_id == credential_id
            ]
            for lid in stale:
                self._leases.pop(lid, None)
            self._leases[lease_id] = _LeaseEntry(
                record=record,
                secret_value=secret_value,
                expires_at_dt=expires,
            )
        return record

    def get_secret_for_provider(self, provider_id: str) -> str | None:
        now = _utc_now()
        with self._lock:
            self._prune_expired_locked(now)
            for entry in self._leases.values():
                if (
                    entry.record.provider_id == provider_id
                    and not entry.record.revoked
                    and entry.expires_at_dt > now
                ):
                    return entry.secret_value
        return None

    def get_active_lease_for_provider(self, provider_id: str) -> CredentialLeaseRecord | None:
        now = _utc_now()
        with self._lock:
            self._prune_expired_locked(now)
            for entry in self._leases.values():
                if (
                    entry.record.provider_id == provider_id
                    and not entry.record.revoked
                    and entry.expires_at_dt > now
                ):
                    return entry.record
        return None

    def list_active_leases(self) -> list[CredentialLeaseRecord]:
        now = _utc_now()
        with self._lock:
            self._prune_expired_locked(now)
            return [
                entry.record
                for entry in self._leases.values()
                if not entry.record.revoked and entry.expires_at_dt > now
            ]

    def list_active_secrets(self) -> list[str]:
        """Used exclusively by outbound secret scanner; never returned via API."""
        now = _utc_now()
        with self._lock:
            self._prune_expired_locked(now)
            return [
                entry.secret_value
                for entry in self._leases.values()
                if not entry.record.revoked and entry.expires_at_dt > now
            ]

    def revoke_lease(self, lease_id: str) -> bool:
        with self._lock:
            entry = self._leases.pop(lease_id, None)
            if entry is None:
                return False
            entry.record.revoked = True
            entry.secret_value = ""
            return True

    def revoke_provider(self, provider_id: str) -> int:
        with self._lock:
            targets = [
                lid
                for lid, entry in self._leases.items()
                if entry.record.provider_id == provider_id
            ]
            for lid in targets:
                entry = self._leases.pop(lid)
                entry.record.revoked = True
                entry.secret_value = ""
            return len(targets)

    def clear_all(self) -> int:
        with self._lock:
            count = len(self._leases)
            for entry in self._leases.values():
                entry.record.revoked = True
                entry.secret_value = ""
            self._leases.clear()
            return count

    def _prune_expired_locked(self, now: datetime) -> None:
        expired = [
            lid for lid, entry in self._leases.items() if entry.expires_at_dt <= now
        ]
        for lid in expired:
            entry = self._leases.pop(lid)
            entry.secret_value = ""
