"""
Budget policy engine (Step 43).
Supports global, provider, model, daily, monthly, and per-request soft/hard limits,
plus explicit unknown_cost_policy (`block`, `confirm`, `allow-with-warning`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import fnmatch
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.models import (
    BudgetEvaluationResult,
    BudgetPolicyRecord,
    BudgetScope,
    CostConfidence,
    UnknownCostPolicy,
)
from sovereign_backend.provider_security.usage_ledger import UsageLedgerService


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _utc_now_iso() -> str:
    return _utc_now().isoformat()


class BudgetPolicyEngine:
    """Evaluates and persists `sovereign_provider_budget_policies`."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        usage_ledger: UsageLedgerService | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._usage = usage_ledger or UsageLedgerService(db_path, busy_timeout_ms=busy_timeout_ms)

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def upsert_policy(
        self,
        *,
        scope: BudgetScope,
        currency: str = "USD",
        provider_id: str | None = None,
        provider_model_pattern: str | None = None,
        soft_limit_minor_units: int | None = None,
        hard_limit_minor_units: int | None = None,
        warning_threshold_percent: int = 80,
        reset_time_zone: str = "UTC",
        unknown_cost_policy: UnknownCostPolicy = "confirm",
        enabled: bool = True,
        budget_policy_id: str | None = None,
    ) -> BudgetPolicyRecord:
        if soft_limit_minor_units is not None and soft_limit_minor_units < 0:
            raise ValueError("soft_limit_minor_units must be non-negative.")
        if hard_limit_minor_units is not None and hard_limit_minor_units < 0:
            raise ValueError("hard_limit_minor_units must be non-negative.")
        if (
            soft_limit_minor_units is not None
            and hard_limit_minor_units is not None
            and soft_limit_minor_units > hard_limit_minor_units
        ):
            raise ValueError("soft_limit_minor_units cannot exceed hard_limit_minor_units.")

        now = _utc_now_iso()
        pid = budget_policy_id or f"budget-{uuid.uuid4().hex}"
        threshold = max(1, min(warning_threshold_percent, 100))

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT budget_policy_id, revision FROM sovereign_provider_budget_policies WHERE budget_policy_id = ?",
                (pid,),
            ).fetchone()
            if existing is not None:
                rev = int(existing["revision"]) + 1
                conn.execute(
                    """
                    UPDATE sovereign_provider_budget_policies
                    SET scope = ?, provider_id = ?, provider_model_pattern = ?,
                        currency = ?, soft_limit_minor_units = ?, hard_limit_minor_units = ?,
                        warning_threshold_percent = ?, reset_time_zone = ?,
                        unknown_cost_policy = ?, enabled = ?, revision = ?, updated_at = ?
                    WHERE budget_policy_id = ?
                    """,
                    (
                        scope,
                        provider_id,
                        provider_model_pattern,
                        currency.upper(),
                        soft_limit_minor_units,
                        hard_limit_minor_units,
                        threshold,
                        reset_time_zone,
                        unknown_cost_policy,
                        1 if enabled else 0,
                        rev,
                        now,
                        pid,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO sovereign_provider_budget_policies (
                        budget_policy_id, scope, provider_id, provider_model_pattern,
                        currency, soft_limit_minor_units, hard_limit_minor_units,
                        warning_threshold_percent, reset_time_zone, unknown_cost_policy,
                        enabled, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        pid,
                        scope,
                        provider_id,
                        provider_model_pattern,
                        currency.upper(),
                        soft_limit_minor_units,
                        hard_limit_minor_units,
                        threshold,
                        reset_time_zone,
                        unknown_cost_policy,
                        1 if enabled else 0,
                        now,
                        now,
                    ),
                )
            conn.commit()
        found = self.get_policy(pid)
        assert found is not None
        return found

    def get_policy(self, budget_policy_id: str) -> BudgetPolicyRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_provider_budget_policies WHERE budget_policy_id = ?",
                (budget_policy_id,),
            ).fetchone()
        return self._row_to_record(row) if row is not None else None

    def list_policies(self, *, enabled_only: bool = False) -> list[BudgetPolicyRecord]:
        sql = "SELECT * FROM sovereign_provider_budget_policies"
        if enabled_only:
            sql += " WHERE enabled = 1"
        sql += " ORDER BY scope ASC, updated_at DESC"
        with self._connect() as conn:
            rows = conn.execute(sql).fetchall()
        return [self._row_to_record(r) for r in rows]

    def evaluate_request(
        self,
        *,
        provider_id: str,
        provider_model_id: str,
        estimated_cost_minor_units: int | None,
        cost_confidence: CostConfidence,
        unknown_cost_confirmed: bool = False,
    ) -> BudgetEvaluationResult:
        policies = self.list_policies(enabled_only=True)
        warnings: list[str] = []
        blocked: list[str] = []
        requires_unknown_confirmation = False

        now = _utc_now()
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()

        for policy in policies:
            if policy.provider_id and policy.provider_id != provider_id:
                continue
            if policy.provider_model_pattern and not fnmatch.fnmatch(
                provider_model_id, policy.provider_model_pattern
            ):
                continue

            if cost_confidence == "unknown" or estimated_cost_minor_units is None:
                if policy.unknown_cost_policy == "block":
                    blocked.append(
                        f"Budget policy ({policy.scope}) blocks requests with unknown cost."
                    )
                elif policy.unknown_cost_policy == "confirm" and not unknown_cost_confirmed:
                    requires_unknown_confirmation = True
                    warnings.append(
                        f"Cost is unknown for {provider_id}/{provider_model_id}; confirmation required."
                    )
                elif policy.unknown_cost_policy == "allow-with-warning":
                    warnings.append(
                        f"Cost is unknown for {provider_id}/{provider_model_id}."
                    )
                continue

            projected = estimated_cost_minor_units
            if policy.scope == "daily":
                spent = self._usage.sum_spend_since(
                    since_iso=day_start,
                    provider_id=policy.provider_id,
                    currency=policy.currency,
                )
                projected += spent
            elif policy.scope == "monthly":
                spent = self._usage.sum_spend_since(
                    since_iso=month_start,
                    provider_id=policy.provider_id,
                    currency=policy.currency,
                )
                projected += spent
            elif policy.scope in ("global", "provider", "model"):
                spent = self._usage.sum_spend_since(
                    since_iso="1970-01-01T00:00:00+00:00",
                    provider_id=policy.provider_id,
                    currency=policy.currency,
                )
                projected += spent

            if policy.hard_limit_minor_units is not None and projected > policy.hard_limit_minor_units:
                blocked.append(
                    f"Hard {policy.scope} budget limit exceeded ({projected} > {policy.hard_limit_minor_units} {policy.currency} minor units)."
                )
            elif policy.soft_limit_minor_units is not None and projected >= policy.soft_limit_minor_units:
                warnings.append(
                    f"Soft {policy.scope} budget limit reached ({projected} >= {policy.soft_limit_minor_units} {policy.currency} minor units)."
                )
            elif policy.hard_limit_minor_units is not None and policy.hard_limit_minor_units > 0:
                pct = (projected * 100) // policy.hard_limit_minor_units
                if pct >= policy.warning_threshold_percent:
                    warnings.append(
                        f"{policy.scope} budget at {pct}% of hard limit."
                    )

        return BudgetEvaluationResult(
            allowed=len(blocked) == 0 and not requires_unknown_confirmation,
            warnings=warnings,
            blocked_reasons=blocked,
            requires_unknown_cost_confirmation=requires_unknown_confirmation,
        )

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> BudgetPolicyRecord:
        return BudgetPolicyRecord(
            budget_policy_id=str(row["budget_policy_id"]),
            scope=str(row["scope"]),  # type: ignore[arg-type]
            provider_id=str(row["provider_id"]) if row["provider_id"] else None,
            provider_model_pattern=str(row["provider_model_pattern"]) if row["provider_model_pattern"] else None,
            currency=str(row["currency"]),
            soft_limit_minor_units=int(row["soft_limit_minor_units"]) if row["soft_limit_minor_units"] is not None else None,
            hard_limit_minor_units=int(row["hard_limit_minor_units"]) if row["hard_limit_minor_units"] is not None else None,
            warning_threshold_percent=int(row["warning_threshold_percent"]),
            reset_time_zone=str(row["reset_time_zone"]),
            unknown_cost_policy=str(row["unknown_cost_policy"]),  # type: ignore[arg-type]
            enabled=bool(row["enabled"]),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
