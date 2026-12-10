"""
Metadata-only provider policy audit log (Step 43).
Never stores prompts, responses, headers, or secrets.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.models import PolicyAuditEventRecord


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProviderAuditService:
    """Repository for `sovereign_provider_policy_audit`."""

    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def log_event(
        self,
        *,
        event_type: str,
        provider_id: str | None = None,
        provider_model_id: str | None = None,
        request_id: str | None = None,
        detail_code: str | None = None,
    ) -> PolicyAuditEventRecord:
        now = _utc_now_iso()
        aid = f"audit-{uuid.uuid4().hex}"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_provider_policy_audit (
                    audit_id, event_type, provider_id, provider_model_id,
                    request_id, detail_code, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (aid, event_type, provider_id, provider_model_id, request_id, detail_code, now),
            )
            conn.commit()
        return PolicyAuditEventRecord(
            audit_id=aid,
            event_type=event_type,
            provider_id=provider_id,
            provider_model_id=provider_model_id,
            request_id=request_id,
            detail_code=detail_code,
            created_at=now,
        )

    def list_events(self, *, limit: int = 100, provider_id: str | None = None) -> list[PolicyAuditEventRecord]:
        sql = "SELECT * FROM sovereign_provider_policy_audit WHERE 1=1"
        params: list[object] = []
        if provider_id:
            sql += " AND provider_id = ?"
            params.append(provider_id)
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 500)))
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            PolicyAuditEventRecord(
                audit_id=str(r["audit_id"]),
                event_type=str(r["event_type"]),
                provider_id=str(r["provider_id"]) if r["provider_id"] else None,
                provider_model_id=str(r["provider_model_id"]) if r["provider_model_id"] else None,
                request_id=str(r["request_id"]) if r["request_id"] else None,
                detail_code=str(r["detail_code"]) if r["detail_code"] else None,
                created_at=str(r["created_at"]),
            )
            for r in rows
        ]
