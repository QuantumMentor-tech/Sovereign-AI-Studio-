"""
Migration planner — Step 29.
Read-only analysis of migration state. Does not mutate the database.
Returns a safe plan for display, CLI, or API consumption.
"""
from __future__ import annotations
import logging
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migration_models import (
    MigrationPlanState, MigrationPlanEntry, MigrationPlanResponse, SchemaStatusResponse,
)
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.database.schema_fingerprint import (
    compute_fingerprint_from_db, short_fingerprint, FINGERPRINT_SHORT_LENGTH,
)

__all__ = ["MigrationPlanner"]

logger = logging.getLogger(__name__)

MINIMUM_SUPPORTED_VERSION = 1


class MigrationPlanner:
    """Read-only migration planner. Never writes to the database."""

    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def _get_applied(self) -> list[tuple[int, str, str]]:
        """Return list of (version, name, checksum) for applied migrations."""
        try:
            with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                rows = conn.execute(
                    "SELECT version, name, checksum FROM sovereign_schema_migrations ORDER BY version ASC"
                ).fetchall()
            return [(r[0], r[1], r[2]) for r in rows]
        except Exception:
            return []

    def build_plan(
        self,
        auto_apply: bool = False,
        verified_backup_available: bool = False,
    ) -> MigrationPlanResponse:
        """Build a migration plan. Read-only. Returns safe plan."""
        applied = self._get_applied()
        applied_versions = {r[0] for r in applied}
        known_by_version = {m.version: m for m in ALL_MIGRATIONS}

        # Detect future schema
        max_applied = max(applied_versions) if applied_versions else 0
        if max_applied > LATEST_VERSION:
            return MigrationPlanResponse(
                plan_state="incompatible",
                current_schema_version=max_applied,
                target_schema_version=LATEST_VERSION,
                pending_migrations=[],
                backup_required=False,
                auto_apply_allowed=False,
                blocking_reasons=[f"Database schema v{max_applied} is newer than this application supports (max: {LATEST_VERSION})."],
            )

        # Checksum validation
        checksum_issues = []
        for version, name, stored_checksum in applied:
            if version in known_by_version:
                expected = known_by_version[version].checksum
                if stored_checksum != expected:
                    checksum_issues.append(f"Migration v{version} checksum mismatch.")
        if checksum_issues:
            return MigrationPlanResponse(
                plan_state="invalid",
                current_schema_version=max_applied,
                target_schema_version=LATEST_VERSION,
                pending_migrations=[],
                backup_required=False,
                auto_apply_allowed=False,
                blocking_reasons=checksum_issues,
            )

        # Pending migrations
        pending_versions = sorted(
            v for v in known_by_version if v not in applied_versions
        )
        if not pending_versions:
            fp = compute_fingerprint_from_db(self._db_path, self._busy_timeout_ms) or "0" * 64
            return MigrationPlanResponse(
                plan_state="current",
                current_schema_version=max_applied,
                target_schema_version=LATEST_VERSION,
                pending_migrations=[],
                backup_required=False,
                auto_apply_allowed=False,
                blocking_reasons=[],
            )

        # Build pending entries
        pending_entries: list[MigrationPlanEntry] = []
        any_backup_required = False
        any_destructive = False
        for v in pending_versions:
            m = known_by_version[v]
            requires_backup = getattr(m, "requires_backup", False)
            risk = getattr(m, "risk_classification", "additive")
            summary = getattr(m, "summary", m.name)
            if requires_backup:
                any_backup_required = True
            if risk == "destructive":
                any_destructive = True
            pending_entries.append(MigrationPlanEntry(
                version=v,
                name=m.name,
                risk_classification=risk,
                requires_backup=requires_backup,
                summary=summary,
            ))

        blocking_reasons: list[str] = []
        plan_state: MigrationPlanState = "upgrade-available"

        if any_destructive:
            blocking_reasons.append("Destructive migrations cannot be auto-applied.")
            plan_state = "upgrade-blocked"
        if any_backup_required and not verified_backup_available:
            blocking_reasons.append("Backup-required migrations are blocked until a verified backup is available.")
            plan_state = "upgrade-blocked"
        if not auto_apply and plan_state == "upgrade-available":
            plan_state = "upgrade-blocked"
            blocking_reasons.append("Auto-apply is disabled. Run: sovereign-backend database migrate")

        auto_apply_allowed = (
            auto_apply and
            not any_destructive and
            (not any_backup_required or verified_backup_available)
        )

        return MigrationPlanResponse(
            plan_state=plan_state,
            current_schema_version=max_applied,
            target_schema_version=LATEST_VERSION,
            pending_migrations=pending_entries,
            backup_required=any_backup_required,
            auto_apply_allowed=auto_apply_allowed,
            blocking_reasons=blocking_reasons,
        )

    def build_schema_status(self) -> SchemaStatusResponse:
        """Build safe schema status for API/CLI/Settings display."""
        plan = self.build_plan()
        fp = compute_fingerprint_from_db(self._db_path, self._busy_timeout_ms) or "0" * 64
        fp_short = short_fingerprint(fp)
        applied = self._get_applied()
        applied_versions = sorted(r[0] for r in applied)
        last_success = max(applied_versions) if applied_versions else 0

        migration_status = "current"
        if plan.plan_state == "incompatible":
            migration_status = "incompatible"
        elif plan.plan_state == "invalid":
            migration_status = "checksum-mismatch"
        elif plan.pending_migrations:
            migration_status = "migration-required"

        return SchemaStatusResponse(
            current_schema_version=plan.current_schema_version,
            latest_supported_schema_version=LATEST_VERSION,
            minimum_supported_schema_version=MINIMUM_SUPPORTED_VERSION,
            migration_status=migration_status,
            pending_migration_count=len(plan.pending_migrations),
            backup_required=plan.backup_required,
            schema_compatible=plan.plan_state not in ("incompatible", "invalid"),
            schema_fingerprint_short=fp_short,
            last_successful_migration_version=last_success,
            plan_state=plan.plan_state,
        )
