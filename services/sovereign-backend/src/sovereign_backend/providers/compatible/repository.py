"""
SQLite repository for compatible provider endpoints and model allowlists — Step 42.
Never stores plaintext credentials or resolved IP addresses.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.providers.compatible.models import (
    CompatibleModelAllowlistEntry,
    CompatibleProviderRecord,
)

__all__ = ["CompatibleProviderRepository"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CompatibleProviderRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _get_allowlist(self, conn, compatible_provider_id: str) -> tuple[CompatibleModelAllowlistEntry, ...]:
        rows = conn.execute(
            """
            SELECT * FROM sovereign_compatible_provider_model_allowlists
            WHERE compatible_provider_id=?
            ORDER BY model_id ASC
            """,
            (compatible_provider_id,),
        ).fetchall()
        return tuple(
            CompatibleModelAllowlistEntry(
                allowlist_id=r["allowlist_id"],
                compatible_provider_id=r["compatible_provider_id"],
                model_id=r["model_id"],
                enabled=bool(r["enabled"]),
                status=r["status"],
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in rows
        )

    def _row_to_record(self, conn, row, *, credential_configured: bool = False) -> CompatibleProviderRecord:
        parsed = urlparse(row["base_url"])
        return CompatibleProviderRecord(
            compatible_provider_id=row["compatible_provider_id"],
            display_name=row["display_name"],
            base_url=row["base_url"],
            hostname=parsed.hostname or "",
            enabled=bool(row["enabled"]),
            credential_configured=credential_configured,
            availability_state=row["availability_state"],
            last_probe_at=row["last_probe_at"],
            last_probe_error_code=row["last_probe_error_code"],
            status=row["status"],
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            archived_at=row["archived_at"],
            allowlist=self._get_allowlist(conn, row["compatible_provider_id"]),
        )

    def create_endpoint(self, *, display_name: str, base_url: str) -> CompatibleProviderRecord:
        pid = str(uuid.uuid4())
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                INSERT INTO sovereign_compatible_provider_endpoints (
                    compatible_provider_id, display_name, base_url, enabled,
                    availability_state, last_probe_at, last_probe_error_code,
                    status, revision, created_at, updated_at, archived_at
                ) VALUES (?, ?, ?, 0, 'not-configured', NULL, NULL, 'active', 1, ?, ?, NULL)
                """,
                (pid, display_name, base_url, now, now),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (pid,),
            ).fetchone()
            return self._row_to_record(conn, row)

    def get_endpoint(self, compatible_provider_id: str, *, credential_configured: bool = False) -> Optional[CompatibleProviderRecord]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            if row is None:
                return None
            return self._row_to_record(conn, row, credential_configured=credential_configured)

    def list_endpoints(self, *, include_archived: bool = False, has_cred_fn=None) -> list[CompatibleProviderRecord]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if include_archived:
                rows = conn.execute(
                    "SELECT * FROM sovereign_compatible_provider_endpoints ORDER BY created_at DESC"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_compatible_provider_endpoints WHERE status='active' ORDER BY created_at DESC"
                ).fetchall()
            return [
                self._row_to_record(
                    conn,
                    r,
                    credential_configured=bool(has_cred_fn(r["compatible_provider_id"])) if has_cred_fn else False,
                )
                for r in rows
            ]

    def update_endpoint(
        self,
        compatible_provider_id: str,
        *,
        display_name: Optional[str] = None,
        base_url: Optional[str] = None,
        enabled: Optional[bool] = None,
        expected_revision: Optional[int] = None,
    ) -> Optional[CompatibleProviderRecord]:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            if row is None:
                return None
            if expected_revision is not None and row["revision"] != expected_revision:
                raise ValueError("Revision mismatch")
            new_name = display_name if display_name is not None else row["display_name"]
            new_url = base_url if base_url is not None else row["base_url"]
            new_enabled = (1 if enabled else 0) if enabled is not None else row["enabled"]
            conn.execute(
                """
                UPDATE sovereign_compatible_provider_endpoints
                SET display_name=?, base_url=?, enabled=?, revision=revision + 1, updated_at=?
                WHERE compatible_provider_id=?
                """,
                (new_name, new_url, new_enabled, now, compatible_provider_id),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            return self._row_to_record(conn, updated)

    def archive_endpoint(self, compatible_provider_id: str) -> Optional[CompatibleProviderRecord]:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                """
                UPDATE sovereign_compatible_provider_endpoints
                SET status='archived', enabled=0, archived_at=?, revision=revision + 1, updated_at=?
                WHERE compatible_provider_id=?
                """,
                (now, now, compatible_provider_id),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            return self._row_to_record(conn, updated)

    def restore_endpoint(self, compatible_provider_id: str) -> Optional[CompatibleProviderRecord]:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                """
                UPDATE sovereign_compatible_provider_endpoints
                SET status='active', archived_at=NULL, revision=revision + 1, updated_at=?
                WHERE compatible_provider_id=?
                """,
                (now, compatible_provider_id),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_compatible_provider_endpoints WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchone()
            return self._row_to_record(conn, updated)

    def update_probe_state(
        self,
        compatible_provider_id: str,
        *,
        availability_state: str,
        last_probe_at: Optional[str] = None,
        last_probe_error_code: Optional[str] = None,
    ) -> None:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                UPDATE sovereign_compatible_provider_endpoints
                SET availability_state=?, last_probe_at=COALESCE(?, last_probe_at),
                    last_probe_error_code=?, revision=revision + 1, updated_at=?
                WHERE compatible_provider_id=?
                """,
                (availability_state, last_probe_at, last_probe_error_code, now, compatible_provider_id),
            )

    def sync_discovered_models(self, compatible_provider_id: str, model_ids: list[str]) -> None:
        now = _now()
        discovered_set = set(model_ids)
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            existing_rows = conn.execute(
                "SELECT model_id FROM sovereign_compatible_provider_model_allowlists WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchall()
            existing_ids = {r["model_id"] for r in existing_rows}

            for mid in existing_ids - discovered_set:
                conn.execute(
                    """
                    UPDATE sovereign_compatible_provider_model_allowlists
                    SET status='unavailable', updated_at=?
                    WHERE compatible_provider_id=? AND model_id=?
                    """,
                    (now, compatible_provider_id, mid),
                )

            for mid in model_ids:
                if mid in existing_ids:
                    conn.execute(
                        """
                        UPDATE sovereign_compatible_provider_model_allowlists
                        SET status='active', updated_at=?
                        WHERE compatible_provider_id=? AND model_id=?
                        """,
                        (now, compatible_provider_id, mid),
                    )
                else:
                    conn.execute(
                        """
                        INSERT INTO sovereign_compatible_provider_model_allowlists (
                            allowlist_id, compatible_provider_id, model_id, enabled, status, created_at, updated_at
                        ) VALUES (?, ?, ?, 0, 'active', ?, ?)
                        """,
                        (str(uuid.uuid4()), compatible_provider_id, mid, now, now),
                    )

    def set_model_allowlist(self, compatible_provider_id: str, enabled_model_ids: list[str]) -> None:
        now = _now()
        enabled_set = set(enabled_model_ids)
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT model_id FROM sovereign_compatible_provider_model_allowlists WHERE compatible_provider_id=?",
                (compatible_provider_id,),
            ).fetchall()
            for r in rows:
                mid = r["model_id"]
                conn.execute(
                    """
                    UPDATE sovereign_compatible_provider_model_allowlists
                    SET enabled=?, updated_at=?
                    WHERE compatible_provider_id=? AND model_id=?
                    """,
                    (1 if mid in enabled_set else 0, now, compatible_provider_id, mid),
                )
