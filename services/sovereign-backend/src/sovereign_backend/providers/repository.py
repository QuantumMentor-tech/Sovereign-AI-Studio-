"""
SQLite repository for external LLM provider state and sanitized usage metadata — Step 38.
Never stores plaintext credentials, prompts, or generated responses.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.providers.models import (
    ProviderAvailabilityState,
    ProviderUsageRecord,
)

__all__ = ["ProviderRepository"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProviderRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def ensure_provider_row(
        self,
        *,
        provider_id: str,
        display_name: str,
        api_surface_version: Optional[str] = None,
    ) -> dict:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
            if row is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_external_providers (
                        provider_id, display_name, enabled, availability_state,
                        api_surface_version, last_probe_at, last_probe_error_code,
                        revision, created_at, updated_at
                    ) VALUES (?, ?, 0, 'not-configured', ?, NULL, NULL, 1, ?, ?)
                    """,
                    (provider_id, display_name, api_surface_version, now, now),
                )
                row = conn.execute(
                    "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                    (provider_id,),
                ).fetchone()
        return dict(row)

    def get_provider_row(self, provider_id: str) -> Optional[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
        return dict(row) if row else None

    def list_provider_rows(self) -> list[dict]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_external_providers ORDER BY provider_id ASC"
            ).fetchall()
        return [dict(r) for r in rows]

    def set_enabled(self, provider_id: str, enabled: bool) -> Optional[dict]:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                """
                UPDATE sovereign_external_providers
                SET enabled=?, revision=revision + 1, updated_at=?
                WHERE provider_id=?
                """,
                (1 if enabled else 0, now, provider_id),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
        return dict(updated) if updated else None

    def update_probe_state(
        self,
        provider_id: str,
        *,
        availability_state: ProviderAvailabilityState,
        api_surface_version: Optional[str] = None,
        last_probe_at: Optional[str] = None,
        last_probe_error_code: Optional[str] = None,
    ) -> Optional[dict]:
        now = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                """
                UPDATE sovereign_external_providers
                SET availability_state=?,
                    api_surface_version=COALESCE(?, api_surface_version),
                    last_probe_at=COALESCE(?, last_probe_at),
                    last_probe_error_code=?,
                    revision=revision + 1,
                    updated_at=?
                WHERE provider_id=?
                """,
                (
                    availability_state,
                    api_surface_version,
                    last_probe_at,
                    last_probe_error_code,
                    now,
                    provider_id,
                ),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_external_providers WHERE provider_id=?",
                (provider_id,),
            ).fetchone()
        return dict(updated) if updated else None

    def save_usage_record(
        self,
        *,
        provider_id: str,
        provider_model_id: str,
        request_id: str,
        input_tokens: Optional[int],
        output_tokens: Optional[int],
        cached_input_tokens: Optional[int],
        total_tokens: Optional[int],
        provider_reported: bool,
        status: str,
        error_category: Optional[str] = None,
        duration_ms: Optional[int] = None,
    ) -> ProviderUsageRecord:
        usage_id = str(uuid.uuid4())
        created_at = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                INSERT INTO sovereign_provider_usage_records (
                    usage_id, provider_id, provider_model_id, request_id,
                    input_tokens, output_tokens, cached_input_tokens,
                    total_tokens, provider_reported, status, error_category,
                    duration_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    usage_id,
                    provider_id,
                    provider_model_id,
                    request_id,
                    input_tokens,
                    output_tokens,
                    cached_input_tokens,
                    total_tokens,
                    1 if provider_reported else 0,
                    status,
                    error_category,
                    duration_ms,
                    created_at,
                ),
            )
        return ProviderUsageRecord(
            usage_id=usage_id,
            provider_id=provider_id,
            provider_model_id=provider_model_id,
            request_id=request_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cached_input_tokens=cached_input_tokens,
            total_tokens=total_tokens,
            provider_reported=provider_reported,
            status=status,
            error_category=error_category,
            duration_ms=duration_ms,
            created_at=created_at,
        )

    def list_usage_records(
        self,
        *,
        provider_id: Optional[str] = None,
        limit: int = 50,
    ) -> list[ProviderUsageRecord]:
        bounded_limit = max(1, min(int(limit), 100))
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            if provider_id:
                rows = conn.execute(
                    """
                    SELECT * FROM sovereign_provider_usage_records
                    WHERE provider_id=?
                    ORDER BY created_at DESC, rowid DESC
                    LIMIT ?
                    """,
                    (provider_id, bounded_limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM sovereign_provider_usage_records
                    ORDER BY created_at DESC, rowid DESC
                    LIMIT ?
                    """,
                    (bounded_limit,),
                ).fetchall()
        return [
            ProviderUsageRecord(
                usage_id=r["usage_id"],
                provider_id=r["provider_id"],
                provider_model_id=r["provider_model_id"],
                request_id=r["request_id"],
                input_tokens=r["input_tokens"],
                output_tokens=r["output_tokens"],
                cached_input_tokens=r["cached_input_tokens"],
                total_tokens=r["total_tokens"],
                provider_reported=bool(r["provider_reported"]),
                status=r["status"],
                error_category=r["error_category"],
                duration_ms=r["duration_ms"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
