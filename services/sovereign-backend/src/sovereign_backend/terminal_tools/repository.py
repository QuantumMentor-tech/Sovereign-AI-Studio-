"""
SQLite repository for Step 53: Sandboxed Terminal Execution.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from sovereign_backend.terminal_tools.models import (
    CommandProposalRecord,
    SandboxBackendRecord,
    SandboxChangeSetRecord,
    SandboxCleanupRecord,
    TerminalExecutionRecord,
)


class TerminalToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Backends ─────────────────────────────────────────────────────────────

    def upsert_sandbox_backend(self, rec: SandboxBackendRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_sandbox_backends (
                    backend_id, backend_type, security_level, version, platform,
                    filesystem_isolation, network_isolation, process_isolation,
                    resource_limits, workspace_snapshot_support, change_detection_support,
                    availability_state, safe_warnings_json, last_probe_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(backend_id) DO UPDATE SET
                    security_level = excluded.security_level,
                    availability_state = excluded.availability_state,
                    safe_warnings_json = excluded.safe_warnings_json,
                    last_probe_at = excluded.last_probe_at
                """,
                (
                    rec.backend_id, rec.backend_type, rec.security_level, rec.version,
                    rec.platform, 1 if rec.filesystem_isolation else 0,
                    1 if rec.network_isolation else 0, 1 if rec.process_isolation else 0,
                    1 if rec.resource_limits else 0, 1 if rec.workspace_snapshot_support else 0,
                    1 if rec.change_detection_support else 0, rec.availability_state,
                    rec.safe_warnings_json, rec.last_probe_at,
                ),
            )
            conn.commit()

    def list_sandbox_backends(self) -> list[SandboxBackendRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_sandbox_backends ORDER BY backend_id ASC"
            ).fetchall()
            return [
                SandboxBackendRecord(
                    backend_id=r["backend_id"],
                    backend_type=r["backend_type"],
                    security_level=r["security_level"],
                    version=r["version"],
                    platform=r["platform"],
                    filesystem_isolation=bool(r["filesystem_isolation"]),
                    network_isolation=bool(r["network_isolation"]),
                    process_isolation=bool(r["process_isolation"]),
                    resource_limits=bool(r["resource_limits"]),
                    workspace_snapshot_support=bool(r["workspace_snapshot_support"]),
                    change_detection_support=bool(r["change_detection_support"]),
                    availability_state=r["availability_state"],
                    safe_warnings_json=r["safe_warnings_json"],
                    last_probe_at=r["last_probe_at"],
                )
                for r in rows
            ]

    # ── Proposals ────────────────────────────────────────────────────────────

    def create_proposal(self, prop: CommandProposalRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_command_proposals (
                    command_proposal_id, workspace_root_id, command_profile_id,
                    command_profile_version, safe_executable_name, logical_arguments_json,
                    display_command, sandbox_backend_id, sandbox_security_level,
                    sandbox_mode, network_policy, resource_limits_json,
                    working_directory_relative, risk_level, state, expires_at,
                    revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prop.command_proposal_id, prop.workspace_root_id, prop.command_profile_id,
                    prop.command_profile_version, prop.safe_executable_name,
                    prop.logical_arguments_json, prop.display_command, prop.sandbox_backend_id,
                    prop.sandbox_security_level, prop.sandbox_mode, prop.network_policy,
                    prop.resource_limits_json, prop.working_directory_relative,
                    prop.risk_level, prop.state, prop.expires_at, prop.revision,
                    prop.created_at, prop.updated_at,
                ),
            )
            conn.commit()

    def get_proposal(self, proposal_id: str) -> CommandProposalRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_command_proposals WHERE command_proposal_id = ?",
                (proposal_id,),
            ).fetchone()
            return self._row_to_proposal(r) if r else None

    def list_proposals(self, *, workspace_root_id: str | None = None) -> list[CommandProposalRecord]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_command_proposals WHERE workspace_root_id = ? ORDER BY created_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_command_proposals ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_proposal(r) for r in rows]

    def update_proposal_state(
        self,
        proposal_id: str,
        *,
        state: str,
        expected_revision: int,
        updated_at: str,
    ) -> CommandProposalRecord:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_command_proposals
                SET state = ?, revision = revision + 1, updated_at = ?
                WHERE command_proposal_id = ? AND revision = ?
                """,
                (state, updated_at, proposal_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Command proposal revision conflict.")
            conn.commit()
        prop = self.get_proposal(proposal_id)
        assert prop is not None
        return prop

    # ── Executions, Change Sets, Cleanup ─────────────────────────────────────

    def create_execution(self, ex: TerminalExecutionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_terminal_executions (
                    execution_id, command_proposal_id, workspace_root_id, command_profile_id,
                    sandbox_backend_id, sandbox_security_level, sandbox_mode,
                    authorization_grant_id, state, exit_code, failure_code,
                    stdout_text, stderr_text, stdout_bytes, stderr_bytes, truncated,
                    cleanup_status, duration_ms, started_at, completed_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ex.execution_id, ex.command_proposal_id, ex.workspace_root_id,
                    ex.command_profile_id, ex.sandbox_backend_id, ex.sandbox_security_level,
                    ex.sandbox_mode, ex.authorization_grant_id, ex.state, ex.exit_code,
                    ex.failure_code, ex.stdout_text, ex.stderr_text, ex.stdout_bytes,
                    ex.stderr_bytes, 1 if ex.truncated else 0, ex.cleanup_status,
                    ex.duration_ms, ex.started_at, ex.completed_at, ex.created_at,
                ),
            )
            conn.commit()

    def update_execution(self, ex: TerminalExecutionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_terminal_executions
                SET state = ?, exit_code = ?, failure_code = ?, stdout_text = ?,
                    stderr_text = ?, stdout_bytes = ?, stderr_bytes = ?, truncated = ?,
                    cleanup_status = ?, duration_ms = ?, started_at = ?, completed_at = ?
                WHERE execution_id = ?
                """,
                (
                    ex.state, ex.exit_code, ex.failure_code, ex.stdout_text,
                    ex.stderr_text, ex.stdout_bytes, ex.stderr_bytes,
                    1 if ex.truncated else 0, ex.cleanup_status, ex.duration_ms,
                    ex.started_at, ex.completed_at, ex.execution_id,
                ),
            )
            conn.commit()

    def get_execution(self, execution_id: str) -> TerminalExecutionRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_terminal_executions WHERE execution_id = ?",
                (execution_id,),
            ).fetchone()
            return self._row_to_exec(r) if r else None

    def list_executions(self, *, workspace_root_id: str | None = None) -> list[TerminalExecutionRecord]:
        with self._connect() as conn:
            if workspace_root_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_terminal_executions WHERE workspace_root_id = ? ORDER BY created_at DESC LIMIT 100",
                    (workspace_root_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_terminal_executions ORDER BY created_at DESC LIMIT 100"
                ).fetchall()
            return [self._row_to_exec(r) for r in rows]

    def mark_active_executions_interrupted(self, now_iso: str) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_terminal_executions
                SET state = 'interrupted', failure_code = 'backend_restarted', completed_at = ?
                WHERE state IN ('queued', 'running', 'executing')
                """,
                (now_iso,),
            )
            conn.commit()
            return cur.rowcount or 0

    def save_change_set(self, cs: SandboxChangeSetRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_sandbox_change_sets (
                    change_set_id, execution_id, workspace_root_id, changes_json,
                    imported_proposal_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    cs.change_set_id, cs.execution_id, cs.workspace_root_id,
                    cs.changes_json, cs.imported_proposal_id, cs.created_at,
                ),
            )
            conn.commit()

    def get_change_set_by_execution(self, execution_id: str) -> SandboxChangeSetRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_sandbox_change_sets WHERE execution_id = ? ORDER BY created_at DESC LIMIT 1",
                (execution_id,),
            ).fetchone()
            if not r:
                return None
            return SandboxChangeSetRecord(
                change_set_id=r["change_set_id"],
                execution_id=r["execution_id"],
                workspace_root_id=r["workspace_root_id"],
                changes_json=r["changes_json"],
                imported_proposal_id=r["imported_proposal_id"],
                created_at=r["created_at"],
            )

    def mark_change_set_imported(self, change_set_id: str, imported_proposal_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_sandbox_change_sets SET imported_proposal_id = ? WHERE change_set_id = ?",
                (imported_proposal_id, change_set_id),
            )
            conn.commit()

    def record_cleanup(self, rec: SandboxCleanupRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_sandbox_cleanup_records (
                    cleanup_id, execution_id, status, detail, cleaned_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (rec.cleanup_id, rec.execution_id, rec.status, rec.detail, rec.cleaned_at),
            )
            conn.commit()

    @staticmethod
    def _row_to_proposal(r: sqlite3.Row) -> CommandProposalRecord:
        return CommandProposalRecord(
            command_proposal_id=r["command_proposal_id"],
            workspace_root_id=r["workspace_root_id"],
            command_profile_id=r["command_profile_id"],
            command_profile_version=r["command_profile_version"],
            safe_executable_name=r["safe_executable_name"],
            logical_arguments_json=r["logical_arguments_json"],
            display_command=r["display_command"],
            sandbox_backend_id=r["sandbox_backend_id"],
            sandbox_security_level=r["sandbox_security_level"],
            sandbox_mode=r["sandbox_mode"],
            network_policy=r["network_policy"],
            resource_limits_json=r["resource_limits_json"],
            working_directory_relative=r["working_directory_relative"],
            risk_level=r["risk_level"],
            state=r["state"],
            expires_at=r["expires_at"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_exec(r: sqlite3.Row) -> TerminalExecutionRecord:
        return TerminalExecutionRecord(
            execution_id=r["execution_id"],
            command_proposal_id=r["command_proposal_id"],
            workspace_root_id=r["workspace_root_id"],
            command_profile_id=r["command_profile_id"],
            sandbox_backend_id=r["sandbox_backend_id"],
            sandbox_security_level=r["sandbox_security_level"],
            sandbox_mode=r["sandbox_mode"],
            authorization_grant_id=r["authorization_grant_id"],
            state=r["state"],
            exit_code=r["exit_code"],
            failure_code=r["failure_code"],
            stdout_text=r["stdout_text"],
            stderr_text=r["stderr_text"],
            stdout_bytes=r["stdout_bytes"],
            stderr_bytes=r["stderr_bytes"],
            truncated=bool(r["truncated"]),
            cleanup_status=r["cleanup_status"],
            duration_ms=r["duration_ms"],
            started_at=r["started_at"],
            completed_at=r["completed_at"],
            created_at=r["created_at"],
        )
