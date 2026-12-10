"""
Metadata-only usage ledger (Step 43).
Records token counts, status, and estimated cost without ever storing prompts or responses.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.models import (
    CostConfidence,
    UsageEventRecord,
    UsageEventStatus,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class UsageLedgerService:
    """Repository for `sovereign_provider_usage_events`."""

    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def record_event(
        self,
        *,
        provider_id: str,
        provider_model_id: str,
        request_kind: str,
        status: UsageEventStatus,
        session_id: str | None = None,
        request_started_at: str | None = None,
        request_completed_at: str | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        cached_input_tokens: int | None = None,
        reasoning_tokens: int | None = None,
        total_tokens: int | None = None,
        provider_reported: bool = False,
        estimated_cost_minor_units: int | None = None,
        currency: str | None = None,
        pricing_profile_id: str | None = None,
        cost_confidence: CostConfidence = "unknown",
        failure_code: str | None = None,
    ) -> UsageEventRecord:
        now = _utc_now_iso()
        event_id = f"usage-{uuid.uuid4().hex}"
        started = request_started_at or now
        completed = request_completed_at or now
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_provider_usage_events (
                    usage_event_id, provider_id, provider_model_id, request_kind,
                    session_id, request_started_at, request_completed_at, status,
                    input_tokens, output_tokens, cached_input_tokens, reasoning_tokens,
                    total_tokens, provider_reported, estimated_cost_minor_units,
                    currency, pricing_profile_id, cost_confidence, failure_code
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    provider_id,
                    provider_model_id,
                    request_kind,
                    session_id,
                    started,
                    completed,
                    status,
                    input_tokens,
                    output_tokens,
                    cached_input_tokens,
                    reasoning_tokens,
                    total_tokens,
                    1 if provider_reported else 0,
                    estimated_cost_minor_units,
                    currency,
                    pricing_profile_id,
                    cost_confidence,
                    failure_code,
                ),
            )
            conn.commit()
        return UsageEventRecord(
            usage_event_id=event_id,
            provider_id=provider_id,
            provider_model_id=provider_model_id,
            request_kind=request_kind,
            session_id=session_id,
            request_started_at=started,
            request_completed_at=completed,
            status=status,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cached_input_tokens=cached_input_tokens,
            reasoning_tokens=reasoning_tokens,
            total_tokens=total_tokens,
            provider_reported=provider_reported,
            estimated_cost_minor_units=estimated_cost_minor_units,
            currency=currency,
            pricing_profile_id=pricing_profile_id,
            cost_confidence=cost_confidence,
            failure_code=failure_code,
        )

    def list_events(
        self,
        *,
        provider_id: str | None = None,
        status: str | None = None,
        limit: int = 100,
    ) -> list[UsageEventRecord]:
        sql = "SELECT * FROM sovereign_provider_usage_events WHERE 1=1"
        params: list[object] = []
        if provider_id:
            sql += " AND provider_id = ?"
            params.append(provider_id)
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY request_started_at DESC LIMIT ?"
        params.append(max(1, min(limit, 500)))
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_record(r) for r in rows]

    def sum_spend_since(
        self,
        *,
        since_iso: str,
        provider_id: str | None = None,
        currency: str = "USD",
    ) -> int:
        sql = """
            SELECT COALESCE(SUM(estimated_cost_minor_units), 0) AS total_spend
            FROM sovereign_provider_usage_events
            WHERE request_started_at >= ?
              AND estimated_cost_minor_units IS NOT NULL
              AND (currency = ? OR currency IS NULL)
              AND status != 'blocked-by-policy'
        """
        params: list[object] = [since_iso, currency]
        if provider_id:
            sql += " AND provider_id = ?"
            params.append(provider_id)
        with self._connect() as conn:
            row = conn.execute(sql, params).fetchone()
        return int(row["total_spend"]) if row is not None else 0

    def summarize(self) -> dict[str, object]:
        now = datetime.now(timezone.utc)
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()
        with self._connect() as conn:
            totals = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_requests,
                    COALESCE(SUM(input_tokens), 0) AS total_input_tokens,
                    COALESCE(SUM(output_tokens), 0) AS total_output_tokens,
                    COALESCE(SUM(total_tokens), 0) AS total_tokens,
                    COALESCE(SUM(estimated_cost_minor_units), 0) AS total_cost_minor_units
                FROM sovereign_provider_usage_events
                WHERE status != 'blocked-by-policy'
                """
            ).fetchone()
        return {
            "total_requests": int(totals["total_requests"]) if totals else 0,
            "total_input_tokens": int(totals["total_input_tokens"]) if totals else 0,
            "total_output_tokens": int(totals["total_output_tokens"]) if totals else 0,
            "total_tokens": int(totals["total_tokens"]) if totals else 0,
            "total_estimated_cost_minor_units": int(totals["total_cost_minor_units"]) if totals else 0,
            "daily_estimated_cost_minor_units": self.sum_spend_since(since_iso=day_start),
            "monthly_estimated_cost_minor_units": self.sum_spend_since(since_iso=month_start),
            "currency": "USD",
            "disclaimer": "Estimated costs are approximate and may differ from official provider billing statements.",
        }

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> UsageEventRecord:
        return UsageEventRecord(
            usage_event_id=str(row["usage_event_id"]),
            provider_id=str(row["provider_id"]),
            provider_model_id=str(row["provider_model_id"]),
            request_kind=str(row["request_kind"]),
            session_id=str(row["session_id"]) if row["session_id"] else None,
            request_started_at=str(row["request_started_at"]),
            request_completed_at=str(row["request_completed_at"]) if row["request_completed_at"] else None,
            status=str(row["status"]),  # type: ignore[arg-type]
            input_tokens=int(row["input_tokens"]) if row["input_tokens"] is not None else None,
            output_tokens=int(row["output_tokens"]) if row["output_tokens"] is not None else None,
            cached_input_tokens=int(row["cached_input_tokens"]) if row["cached_input_tokens"] is not None else None,
            reasoning_tokens=int(row["reasoning_tokens"]) if row["reasoning_tokens"] is not None else None,
            total_tokens=int(row["total_tokens"]) if row["total_tokens"] is not None else None,
            provider_reported=bool(row["provider_reported"]),
            estimated_cost_minor_units=(
                int(row["estimated_cost_minor_units"])
                if row["estimated_cost_minor_units"] is not None
                else None
            ),
            currency=str(row["currency"]) if row["currency"] else None,
            pricing_profile_id=str(row["pricing_profile_id"]) if row["pricing_profile_id"] else None,
            cost_confidence=str(row["cost_confidence"]),  # type: ignore[arg-type]
            failure_code=str(row["failure_code"]) if row["failure_code"] else None,
        )
