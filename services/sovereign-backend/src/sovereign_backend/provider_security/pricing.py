"""
Versioned pricing profiles and honest cost estimation (Step 43).
- Costs are stored in integer minor units (e.g., USD micro-cents or cents; default USD_MICRO = 1/1_000_000 USD or USD_CENTS; we use minor_units = 1/10_000 USD i.e. 0.01 cent = $0.0001, or configurable currency).
- Never fabricates exact costs when pricing profile is missing (`cost_confidence = 'unknown'`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import fnmatch
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.models import (
    CostConfidence,
    PricingProfileRecord,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class PricingService:
    """Repository and calculator for versioned provider pricing profiles."""

    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def upsert_profile(
        self,
        *,
        provider_id: str,
        provider_model_pattern: str,
        currency: str,
        input_cost_per_million_tokens: int,
        output_cost_per_million_tokens: int,
        cached_input_cost_per_million_tokens: int | None = None,
        reasoning_cost_per_million_tokens: int | None = None,
        effective_from: str | None = None,
        effective_until: str | None = None,
        source_label: str = "user-configured",
        pricing_profile_id: str | None = None,
    ) -> PricingProfileRecord:
        if input_cost_per_million_tokens < 0 or output_cost_per_million_tokens < 0:
            raise ValueError("Token costs must be non-negative integers.")
        now = _utc_now_iso()
        eff_from = effective_from or now
        pid = pricing_profile_id or f"price-{uuid.uuid4().hex}"
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT pricing_profile_id, revision, created_at FROM sovereign_provider_pricing_profiles WHERE pricing_profile_id = ?",
                (pid,),
            ).fetchone()
            if existing is not None:
                rev = int(existing["revision"]) + 1
                conn.execute(
                    """
                    UPDATE sovereign_provider_pricing_profiles
                    SET provider_id = ?, provider_model_pattern = ?, currency = ?,
                        input_cost_per_million_tokens = ?, output_cost_per_million_tokens = ?,
                        cached_input_cost_per_million_tokens = ?, reasoning_cost_per_million_tokens = ?,
                        effective_from = ?, effective_until = ?, source_label = ?,
                        revision = ?, updated_at = ?
                    WHERE pricing_profile_id = ?
                    """,
                    (
                        provider_id,
                        provider_model_pattern,
                        currency.upper(),
                        input_cost_per_million_tokens,
                        output_cost_per_million_tokens,
                        cached_input_cost_per_million_tokens,
                        reasoning_cost_per_million_tokens,
                        eff_from,
                        effective_until,
                        source_label,
                        rev,
                        now,
                        pid,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO sovereign_provider_pricing_profiles (
                        pricing_profile_id, provider_id, provider_model_pattern, currency,
                        input_cost_per_million_tokens, output_cost_per_million_tokens,
                        cached_input_cost_per_million_tokens, reasoning_cost_per_million_tokens,
                        effective_from, effective_until, source_label, status,
                        revision, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', 1, ?, ?)
                    """,
                    (
                        pid,
                        provider_id,
                        provider_model_pattern,
                        currency.upper(),
                        input_cost_per_million_tokens,
                        output_cost_per_million_tokens,
                        cached_input_cost_per_million_tokens,
                        reasoning_cost_per_million_tokens,
                        eff_from,
                        effective_until,
                        source_label,
                        now,
                        now,
                    ),
                )
            conn.commit()
        found = self.get_profile(pid)
        assert found is not None
        return found

    def get_profile(self, pricing_profile_id: str) -> PricingProfileRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_provider_pricing_profiles WHERE pricing_profile_id = ?",
                (pricing_profile_id,),
            ).fetchone()
        return self._row_to_record(row) if row is not None else None

    def list_profiles(self, *, provider_id: str | None = None, include_archived: bool = False) -> list[PricingProfileRecord]:
        sql = "SELECT * FROM sovereign_provider_pricing_profiles WHERE 1=1"
        params: list[object] = []
        if provider_id:
            sql += " AND provider_id = ?"
            params.append(provider_id)
        if not include_archived:
            sql += " AND status = 'active'"
        sql += " ORDER BY provider_id ASC, effective_from DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_record(r) for r in rows]

    def find_matching_profile(self, provider_id: str, provider_model_id: str) -> PricingProfileRecord | None:
        candidates = self.list_profiles(provider_id=provider_id, include_archived=False)
        for profile in candidates:
            if fnmatch.fnmatch(provider_model_id, profile.provider_model_pattern):
                return profile
        return None

    def estimate_cost(
        self,
        *,
        provider_id: str,
        provider_model_id: str,
        input_tokens: int | None,
        output_tokens: int | None,
        cached_input_tokens: int | None = None,
        reasoning_tokens: int | None = None,
        provider_reported: bool = False,
    ) -> tuple[int | None, str | None, str | None, CostConfidence]:
        """
        Returns (estimated_cost_minor_units, currency, pricing_profile_id, cost_confidence).
        """
        profile = self.find_matching_profile(provider_id, provider_model_id)
        if profile is None or input_tokens is None or output_tokens is None:
            return None, None, None, "unknown"

        in_tok = max(0, input_tokens)
        out_tok = max(0, output_tokens)
        cached_tok = max(0, cached_input_tokens or 0)
        reason_tok = max(0, reasoning_tokens or 0)

        total_minor = (
            (in_tok * profile.input_cost_per_million_tokens)
            + (out_tok * profile.output_cost_per_million_tokens)
            + (cached_tok * (profile.cached_input_cost_per_million_tokens or 0))
            + (reason_tok * (profile.reasoning_cost_per_million_tokens or profile.output_cost_per_million_tokens))
        ) // 1_000_000

        confidence: CostConfidence = "calculated" if provider_reported else "estimated"
        return total_minor, profile.currency, profile.pricing_profile_id, confidence

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> PricingProfileRecord:
        return PricingProfileRecord(
            pricing_profile_id=str(row["pricing_profile_id"]),
            provider_id=str(row["provider_id"]),
            provider_model_pattern=str(row["provider_model_pattern"]),
            currency=str(row["currency"]),
            input_cost_per_million_tokens=int(row["input_cost_per_million_tokens"]),
            output_cost_per_million_tokens=int(row["output_cost_per_million_tokens"]),
            cached_input_cost_per_million_tokens=(
                int(row["cached_input_cost_per_million_tokens"])
                if row["cached_input_cost_per_million_tokens"] is not None
                else None
            ),
            reasoning_cost_per_million_tokens=(
                int(row["reasoning_cost_per_million_tokens"])
                if row["reasoning_cost_per_million_tokens"] is not None
                else None
            ),
            effective_from=str(row["effective_from"]),
            effective_until=str(row["effective_until"]) if row["effective_until"] else None,
            source_label=str(row["source_label"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
