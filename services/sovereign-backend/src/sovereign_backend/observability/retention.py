"""
Configurable local retention policy and bounded batch pruning for Step 50.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    DEFAULT_PRUNE_BATCH_SIZE,
    MAX_RETENTION_DAYS,
    MIN_RETENTION_DAYS,
    RetentionPolicyRecord,
    RetentionRunRecord,
    utc_now_iso,
)
from sovereign_backend.observability.repository import ObservabilityRepository


def _validate_days(value: int, field_name: str) -> int:
    if value < MIN_RETENTION_DAYS or value > MAX_RETENTION_DAYS:
        raise ValueError(
            f"{field_name} ({value}) must be between {MIN_RETENTION_DAYS} and {MAX_RETENTION_DAYS} days."
        )
    return value


class RetentionService:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def get_policy(self) -> RetentionPolicyRecord:
        return self._repo.get_retention_policy()

    def update_policy(
        self,
        *,
        task_history_days: int,
        security_audit_days: int,
        performance_metrics_days: int,
        completed_events_days: int,
        failed_events_days: int,
    ) -> RetentionPolicyRecord:
        policy = RetentionPolicyRecord(
            policy_id="default",
            task_history_days=_validate_days(task_history_days, "task_history_days"),
            security_audit_days=_validate_days(security_audit_days, "security_audit_days"),
            performance_metrics_days=_validate_days(performance_metrics_days, "performance_metrics_days"),
            completed_events_days=_validate_days(completed_events_days, "completed_events_days"),
            failed_events_days=_validate_days(failed_events_days, "failed_events_days"),
            updated_at=utc_now_iso(),
        )
        self._repo.upsert_retention_policy(policy)
        return policy

    def run_pruning(self, *, batch_size: int = DEFAULT_PRUNE_BATCH_SIZE) -> RetentionRunRecord:
        policy = self._repo.get_retention_policy()
        now = datetime.now(timezone.utc)
        trace_cutoff = (now - timedelta(days=policy.task_history_days)).isoformat()
        metric_cutoff = (now - timedelta(days=policy.performance_metrics_days)).isoformat()
        return self._repo.prune_expired(
            run_id=new_uuid4(),
            trace_cutoff_iso=trace_cutoff,
            metric_cutoff_iso=metric_cutoff,
            batch_size=min(max(1, batch_size), DEFAULT_PRUNE_BATCH_SIZE),
        )
