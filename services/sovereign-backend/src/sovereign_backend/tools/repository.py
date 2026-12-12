"""
SQLite repository for Step 51: Unified Tool Protocol and Tool Registry.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from sovereign_backend.tools.models import (
    ToolCompatibilityRecord,
    ToolDefinitionRecord,
    ToolEnableStateRecord,
    ToolInvocationEventRecord,
    ToolInvocationRecord,
    ToolValidationRecord,
    ToolVersionRecord,
)


class ToolRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def upsert_definition(self, defn: ToolDefinitionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_definitions (
                    tool_id, display_name, description, category, current_version,
                    status, risk_level, side_effect_class, created_by, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tool_id) DO UPDATE SET
                    display_name = excluded.display_name,
                    description = excluded.description,
                    current_version = excluded.current_version,
                    status = excluded.status,
                    risk_level = excluded.risk_level,
                    side_effect_class = excluded.side_effect_class,
                    updated_at = excluded.updated_at
                """,
                (
                    defn.tool_id, defn.display_name, defn.description, defn.category,
                    defn.current_version, defn.status, defn.risk_level,
                    defn.side_effect_class, defn.created_by, defn.created_at, defn.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_tool_enable_states (tool_id, enabled, revision, updated_by, updated_at)
                VALUES (?, 0, 1, 'system', ?)
                ON CONFLICT(tool_id) DO NOTHING
                """,
                (defn.tool_id, defn.created_at),
            )
            conn.commit()

    def get_definition(self, tool_id: str) -> ToolDefinitionRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_tool_definitions WHERE tool_id = ?",
                (tool_id,),
            ).fetchone()
            return self._row_to_def(r) if r else None

    def list_definitions(self) -> list[ToolDefinitionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_tool_definitions ORDER BY tool_id ASC"
            ).fetchall()
            return [self._row_to_def(r) for r in rows]

    def insert_version_if_missing(self, ver: ToolVersionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_versions (
                    tool_version_id, tool_id, version, protocol_version, manifest_json,
                    manifest_checksum, status, created_at, superseded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tool_id, version) DO NOTHING
                """,
                (
                    ver.tool_version_id, ver.tool_id, ver.version, ver.protocol_version,
                    ver.manifest_json, ver.manifest_checksum, ver.status,
                    ver.created_at, ver.superseded_at,
                ),
            )
            conn.commit()

    def get_version(self, tool_id: str, version: str) -> ToolVersionRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_tool_versions WHERE tool_id = ? AND version = ?",
                (tool_id, version),
            ).fetchone()
            return self._row_to_ver(r) if r else None

    def list_versions(self, tool_id: str) -> list[ToolVersionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_tool_versions WHERE tool_id = ? ORDER BY created_at DESC",
                (tool_id,),
            ).fetchall()
            return [self._row_to_ver(r) for r in rows]

    def get_enable_state(self, tool_id: str) -> ToolEnableStateRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_tool_enable_states WHERE tool_id = ?",
                (tool_id,),
            ).fetchone()
            if not r:
                return None
            return ToolEnableStateRecord(
                tool_id=r["tool_id"],
                enabled=bool(r["enabled"]),
                revision=r["revision"],
                updated_by=r["updated_by"],
                updated_at=r["updated_at"],
            )

    def set_enable_state(
        self,
        tool_id: str,
        *,
        enabled: bool,
        expected_revision: int,
        updated_by: str,
        updated_at: str,
    ) -> ToolEnableStateRecord:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_tool_enable_states
                SET enabled = ?, revision = revision + 1, updated_by = ?, updated_at = ?
                WHERE tool_id = ? AND revision = ?
                """,
                (1 if enabled else 0, updated_by, updated_at, tool_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError(f"Revision conflict or missing enable state for tool '{tool_id}'.")
            conn.execute(
                "UPDATE sovereign_tool_definitions SET status = ?, updated_at = ? WHERE tool_id = ?",
                ("available" if enabled else "disabled", updated_at, tool_id),
            )
            conn.commit()
        state = self.get_enable_state(tool_id)
        assert state is not None
        return state

    def record_validation(self, val: ToolValidationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_registry_validations (
                    validation_id, tool_id, version, valid, checksum_matched, errors_json, validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    val.validation_id, val.tool_id, val.version,
                    1 if val.valid else 0, 1 if val.checksum_matched else 0,
                    val.errors_json, val.validated_at,
                ),
            )
            conn.commit()

    def list_validations(self, tool_id: str | None = None) -> list[ToolValidationRecord]:
        with self._connect() as conn:
            if tool_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_tool_registry_validations WHERE tool_id = ? ORDER BY validated_at DESC LIMIT 20",
                    (tool_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_tool_registry_validations ORDER BY validated_at DESC LIMIT 50"
                ).fetchall()
            return [
                ToolValidationRecord(
                    validation_id=r["validation_id"],
                    tool_id=r["tool_id"],
                    version=r["version"],
                    valid=bool(r["valid"]),
                    checksum_matched=bool(r["checksum_matched"]),
                    errors_json=r["errors_json"],
                    validated_at=r["validated_at"],
                )
                for r in rows
            ]

    def record_compatibility(self, rec: ToolCompatibilityRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_compatibility_results (
                    compatibility_id, tool_id, version, status, reasons_json, evaluated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.compatibility_id, rec.tool_id, rec.version,
                    rec.status, rec.reasons_json, rec.evaluated_at,
                ),
            )
            conn.commit()

    def create_invocation(self, inv: ToolInvocationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_invocations (
                    invocation_id, tool_id, tool_version, execution_run_id,
                    execution_run_step_id, authorization_grant_id, state, input_digest,
                    output_size_bytes, started_at, completed_at, failure_code,
                    trace_id, span_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    inv.invocation_id, inv.tool_id, inv.tool_version, inv.execution_run_id,
                    inv.execution_run_step_id, inv.authorization_grant_id, inv.state,
                    inv.input_digest, inv.output_size_bytes, inv.started_at,
                    inv.completed_at, inv.failure_code, inv.trace_id, inv.span_id, inv.created_at,
                ),
            )
            conn.commit()

    def update_invocation(self, inv: ToolInvocationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_tool_invocations
                SET state = ?, output_size_bytes = ?, started_at = ?, completed_at = ?, failure_code = ?
                WHERE invocation_id = ?
                """,
                (
                    inv.state, inv.output_size_bytes, inv.started_at,
                    inv.completed_at, inv.failure_code, inv.invocation_id,
                ),
            )
            conn.commit()

    def get_invocation(self, invocation_id: str) -> ToolInvocationRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_tool_invocations WHERE invocation_id = ?",
                (invocation_id,),
            ).fetchone()
            if not r:
                return None
            return ToolInvocationRecord(
                invocation_id=r["invocation_id"],
                tool_id=r["tool_id"],
                tool_version=r["tool_version"],
                execution_run_id=r["execution_run_id"],
                execution_run_step_id=r["execution_run_step_id"],
                authorization_grant_id=r["authorization_grant_id"],
                state=r["state"],
                input_digest=r["input_digest"],
                output_size_bytes=r["output_size_bytes"],
                started_at=r["started_at"],
                completed_at=r["completed_at"],
                failure_code=r["failure_code"],
                trace_id=r["trace_id"],
                span_id=r["span_id"],
                created_at=r["created_at"],
            )

    def append_invocation_event(self, ev: ToolInvocationEventRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_tool_invocation_events (
                    event_id, invocation_id, tool_id, sequence, stage,
                    progress_kind, progress_value, safe_message, occurred_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ev.event_id, ev.invocation_id, ev.tool_id, ev.sequence,
                    ev.stage, ev.progress_kind, ev.progress_value,
                    ev.safe_message, ev.occurred_at,
                ),
            )
            conn.commit()

    @staticmethod
    def _row_to_def(r: sqlite3.Row) -> ToolDefinitionRecord:
        return ToolDefinitionRecord(
            tool_id=r["tool_id"],
            display_name=r["display_name"],
            description=r["description"],
            category=r["category"],
            current_version=r["current_version"],
            status=r["status"],
            risk_level=r["risk_level"],
            side_effect_class=r["side_effect_class"],
            created_by=r["created_by"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_ver(r: sqlite3.Row) -> ToolVersionRecord:
        return ToolVersionRecord(
            tool_version_id=r["tool_version_id"],
            tool_id=r["tool_id"],
            version=r["version"],
            protocol_version=r["protocol_version"],
            manifest_json=r["manifest_json"],
            manifest_checksum=r["manifest_checksum"],
            status=r["status"],
            created_at=r["created_at"],
            superseded_at=r["superseded_at"],
        )
