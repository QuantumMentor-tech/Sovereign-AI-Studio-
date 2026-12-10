"""
Backend in-memory Credential Broker (Step 43).
- Holds active secrets ONLY in memory via CredentialLeaseManager.
- Stores ONLY non-secret metadata in SQLite (`sovereign_provider_credential_metadata`).
- Never persists secrets to disk, logs, or responses.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.credential_leases import CredentialLeaseManager
from sovereign_backend.provider_security.models import (
    CredentialLeaseRecord,
    CredentialMetadataRecord,
    CredentialState,
    StorageMode,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class CredentialBroker:
    """In-memory credential broker + SQLite metadata repository."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        lease_manager: CredentialLeaseManager | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._leases = lease_manager or CredentialLeaseManager()

    @property
    def lease_manager(self) -> CredentialLeaseManager:
        return self._leases

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def activate_credential(
        self,
        *,
        provider_id: str,
        secret_value: str,
        display_label: str,
        storage_mode: StorageMode = "os-encrypted",
        credential_id: str | None = None,
        ttl_seconds: int | None = None,
    ) -> tuple[CredentialMetadataRecord, CredentialLeaseRecord]:
        now = _utc_now_iso()
        cid = credential_id or f"cred-{uuid.uuid4().hex}"
        state: CredentialState = (
            "configured-persistent" if storage_mode == "os-encrypted" else "configured-session-only"
        )
        lease = self._leases.activate(
            credential_id=cid,
            provider_id=provider_id,
            secret_value=secret_value,
            ttl_seconds=ttl_seconds,
        )
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT credential_id, revision, created_at FROM sovereign_provider_credential_metadata WHERE provider_id = ?",
                (provider_id,),
            ).fetchone()
            if existing is not None:
                cid = str(existing["credential_id"])
                revision = int(existing["revision"]) + 1
                created_at = str(existing["created_at"])
                # Re-bind lease to canonical credential_id
                lease = self._leases.activate(
                    credential_id=cid,
                    provider_id=provider_id,
                    secret_value=secret_value,
                    ttl_seconds=ttl_seconds,
                )
                conn.execute(
                    """
                    UPDATE sovereign_provider_credential_metadata
                    SET display_label = ?, storage_mode = ?, credential_state = ?,
                        revision = ?, updated_at = ?, failure_code = NULL
                    WHERE credential_id = ?
                    """,
                    (display_label, storage_mode, state, revision, now, cid),
                )
            else:
                revision = 1
                created_at = now
                conn.execute(
                    """
                    INSERT INTO sovereign_provider_credential_metadata (
                        credential_id, provider_id, display_label, storage_mode,
                        credential_state, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (cid, provider_id, display_label, storage_mode, state, revision, created_at, now),
                )
            conn.commit()
        record = self.get_metadata_by_id(cid)
        assert record is not None
        return record, lease

    def get_secret(self, provider_id: str) -> str | None:
        """Return active in-memory secret for outbound provider adapter only."""
        return self._leases.get_secret_for_provider(provider_id)

    def mark_validated(self, provider_id: str, *, valid: bool, failure_code: str | None = None) -> None:
        now = _utc_now_iso()
        with self._connect() as conn:
            if valid:
                conn.execute(
                    """
                    UPDATE sovereign_provider_credential_metadata
                    SET last_validated_at = ?, failure_code = NULL, updated_at = ?
                    WHERE provider_id = ?
                    """,
                    (now, now, provider_id),
                )
            else:
                conn.execute(
                    """
                    UPDATE sovereign_provider_credential_metadata
                    SET credential_state = 'invalid', failure_code = ?, updated_at = ?
                    WHERE provider_id = ?
                    """,
                    (failure_code or "validation_failed", now, provider_id),
                )
            conn.commit()

    def mark_used(self, provider_id: str) -> None:
        now = _utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_provider_credential_metadata
                SET last_used_at = ?, updated_at = ?
                WHERE provider_id = ?
                """,
                (now, now, provider_id),
            )
            conn.commit()

    def revoke_lease(self, lease_id: str) -> bool:
        return self._leases.revoke_lease(lease_id)

    def revoke_provider_credential(self, provider_id: str) -> bool:
        self._leases.revoke_provider(provider_id)
        now = _utc_now_iso()
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_provider_credential_metadata
                SET credential_state = 'revoked', revision = revision + 1, updated_at = ?
                WHERE provider_id = ?
                """,
                (now, provider_id),
            )
            conn.commit()
            return cur.rowcount > 0

    def delete_provider_credential(self, provider_id: str) -> bool:
        self._leases.revoke_provider(provider_id)
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM sovereign_provider_credential_metadata WHERE provider_id = ?",
                (provider_id,),
            )
            conn.commit()
            return cur.rowcount > 0

    def list_metadata(self) -> list[CredentialMetadataRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT credential_id, provider_id, display_label, storage_mode,
                       credential_state, revision, created_at, updated_at,
                       last_validated_at, last_used_at, failure_code
                FROM sovereign_provider_credential_metadata
                ORDER BY provider_id ASC
                """
            ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def get_metadata_by_provider(self, provider_id: str) -> CredentialMetadataRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT credential_id, provider_id, display_label, storage_mode,
                       credential_state, revision, created_at, updated_at,
                       last_validated_at, last_used_at, failure_code
                FROM sovereign_provider_credential_metadata
                WHERE provider_id = ?
                """,
                (provider_id,),
            ).fetchone()
        return self._row_to_record(row) if row is not None else None

    def get_metadata_by_id(self, credential_id: str) -> CredentialMetadataRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT credential_id, provider_id, display_label, storage_mode,
                       credential_state, revision, created_at, updated_at,
                       last_validated_at, last_used_at, failure_code
                FROM sovereign_provider_credential_metadata
                WHERE credential_id = ?
                """,
                (credential_id,),
            ).fetchone()
        return self._row_to_record(row) if row is not None else None

    def clear_all_in_memory(self) -> int:
        return self._leases.clear_all()

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> CredentialMetadataRecord:
        return CredentialMetadataRecord(
            credential_id=str(row["credential_id"]),
            provider_id=str(row["provider_id"]),
            display_label=str(row["display_label"]),
            storage_mode=str(row["storage_mode"]),  # type: ignore[arg-type]
            credential_state=str(row["credential_state"]),  # type: ignore[arg-type]
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            last_validated_at=str(row["last_validated_at"]) if row["last_validated_at"] else None,
            last_used_at=str(row["last_used_at"]) if row["last_used_at"] else None,
            failure_code=str(row["failure_code"]) if row["failure_code"] else None,
        )
