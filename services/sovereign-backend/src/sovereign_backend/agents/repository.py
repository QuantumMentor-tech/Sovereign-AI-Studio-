"""
SQLite repository for Phase 8 Step 46 Agent Registry and Skill Manifest System.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.agents.models import (
    AgentDefinitionRecord,
    AgentSkillAssignmentRecord,
    AgentVersionRecord,
    AssignmentType,
    SkillDefinitionRecord,
    SkillVersionRecord,
)
from sovereign_backend.database.connection import open_connection


class AgentRegistryRepository:
    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def upsert_builtin_agent(
        self,
        *,
        manifest: dict[str, object],
        checksum: str,
        valid: bool,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        agent_id = str(manifest["agent_id"])
        version = str(manifest["implementation_version"])
        status = "disabled" if valid else "invalid"
        manifest_json = json.dumps(manifest, sort_keys=True)

        with self._connect() as conn:
            existing_ver = conn.execute(
                "SELECT manifest_checksum FROM sovereign_agent_versions WHERE agent_id = ? AND version = ?",
                (agent_id, version),
            ).fetchone()
            if existing_ver is not None:
                if str(existing_ver["manifest_checksum"]) != checksum:
                    raise ValueError(
                        f"Checksum mismatch for immutable built-in agent '{agent_id}' v{version}."
                    )
            else:
                conn.execute(
                    """
                    INSERT INTO sovereign_agent_versions (
                        agent_version_id, agent_id, version, manifest_json,
                        manifest_checksum, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (f"aver-{uuid.uuid4().hex}", agent_id, version, manifest_json, checksum, status, now),
                )

            existing_def = conn.execute(
                "SELECT agent_id FROM sovereign_agent_definitions WHERE agent_id = ?",
                (agent_id,),
            ).fetchone()
            if existing_def is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_agent_definitions (
                        agent_id, display_name, description, agent_category,
                        current_version, status, risk_level, human_review_policy,
                        created_by, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        agent_id,
                        str(manifest["display_name"]),
                        str(manifest["description"]),
                        str(manifest["agent_category"]),
                        version,
                        status,
                        str(manifest["risk_level"]),
                        str(manifest["human_review_policy"]),
                        str(manifest.get("created_by", "sovereign-built-in")),
                        now,
                        now,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE sovereign_agent_definitions
                    SET display_name = ?, description = ?, current_version = ?,
                        risk_level = ?, human_review_policy = ?, updated_at = ?
                    WHERE agent_id = ?
                    """,
                    (
                        str(manifest["display_name"]),
                        str(manifest["description"]),
                        version,
                        str(manifest["risk_level"]),
                        str(manifest["human_review_policy"]),
                        now,
                        agent_id,
                    ),
                )

            existing_enable = conn.execute(
                "SELECT agent_id FROM sovereign_agent_enable_states WHERE agent_id = ?",
                (agent_id,),
            ).fetchone()
            if existing_enable is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_agent_enable_states (
                        agent_enable_state_id, agent_id, enabled, revision, updated_at
                    ) VALUES (?, ?, 0, 1, ?)
                    """,
                    (f"aen-{uuid.uuid4().hex}", agent_id, now),
                )
            conn.commit()

    def upsert_builtin_skill(
        self,
        *,
        manifest: dict[str, object],
        checksum: str,
        valid: bool,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        skill_id = str(manifest["skill_id"])
        version = str(manifest["implementation_version"])
        status = str(manifest.get("status", "future")) if valid else "invalid"
        manifest_json = json.dumps(manifest, sort_keys=True)

        with self._connect() as conn:
            existing_ver = conn.execute(
                "SELECT manifest_checksum FROM sovereign_skill_versions WHERE skill_id = ? AND version = ?",
                (skill_id, version),
            ).fetchone()
            if existing_ver is not None:
                if str(existing_ver["manifest_checksum"]) != checksum:
                    raise ValueError(
                        f"Checksum mismatch for immutable built-in skill '{skill_id}' v{version}."
                    )
            else:
                conn.execute(
                    """
                    INSERT INTO sovereign_skill_versions (
                        skill_version_id, skill_id, version, manifest_json,
                        manifest_checksum, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (f"sver-{uuid.uuid4().hex}", skill_id, version, manifest_json, checksum, status, now),
                )

            existing_def = conn.execute(
                "SELECT skill_id FROM sovereign_skill_definitions WHERE skill_id = ?",
                (skill_id,),
            ).fetchone()
            if existing_def is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_skill_definitions (
                        skill_id, display_name, description, skill_category,
                        current_version, status, risk_level, created_by, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        skill_id,
                        str(manifest["display_name"]),
                        str(manifest["description"]),
                        str(manifest["skill_category"]),
                        version,
                        status,
                        str(manifest["risk_level"]),
                        str(manifest.get("created_by", "sovereign-built-in")),
                        now,
                        now,
                    ),
                )
            conn.commit()

    def ensure_assignment(
        self,
        *,
        agent_id: str,
        agent_version: str,
        skill_id: str,
        skill_version: str,
        assignment_type: AssignmentType,
    ) -> AgentSkillAssignmentRecord:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_agent_skill_assignments WHERE agent_id = ? AND skill_id = ?",
                (agent_id, skill_id),
            ).fetchone()
            if row is None:
                aid = f"asgn-{uuid.uuid4().hex}"
                conn.execute(
                    """
                    INSERT INTO sovereign_agent_skill_assignments (
                        assignment_id, agent_id, agent_version, skill_id, skill_version,
                        assignment_type, enabled, configuration_json, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 1, '{}', 1, ?, ?)
                    """,
                    (aid, agent_id, agent_version, skill_id, skill_version, assignment_type, now, now),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM sovereign_agent_skill_assignments WHERE assignment_id = ?",
                    (aid,),
                ).fetchone()
        assert row is not None
        return self._row_to_assignment(row)

    def remove_assignment(self, *, agent_id: str, skill_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM sovereign_agent_skill_assignments WHERE agent_id = ? AND skill_id = ?",
                (agent_id, skill_id),
            )
            conn.commit()
            return cur.rowcount > 0

    def list_assignments_for_agent(self, agent_id: str) -> list[AgentSkillAssignmentRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_agent_skill_assignments WHERE agent_id = ? ORDER BY assignment_type ASC, skill_id ASC",
                (agent_id,),
            ).fetchall()
        return [self._row_to_assignment(r) for r in rows]

    def list_agents(self) -> list[AgentDefinitionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT d.*, e.enabled, e.revision AS enable_revision,
                       v.manifest_json, v.manifest_checksum
                FROM sovereign_agent_definitions d
                LEFT JOIN sovereign_agent_enable_states e ON e.agent_id = d.agent_id
                LEFT JOIN sovereign_agent_versions v ON v.agent_id = d.agent_id AND v.version = d.current_version
                ORDER BY d.agent_id ASC
                """
            ).fetchall()
        return [self._row_to_agent(r) for r in rows]

    def get_agent(self, agent_id: str) -> AgentDefinitionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT d.*, e.enabled, e.revision AS enable_revision,
                       v.manifest_json, v.manifest_checksum
                FROM sovereign_agent_definitions d
                LEFT JOIN sovereign_agent_enable_states e ON e.agent_id = d.agent_id
                LEFT JOIN sovereign_agent_versions v ON v.agent_id = d.agent_id AND v.version = d.current_version
                WHERE d.agent_id = ?
                """,
                (agent_id,),
            ).fetchone()
        return self._row_to_agent(row) if row is not None else None

    def list_agent_versions(self, agent_id: str) -> list[AgentVersionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_agent_versions WHERE agent_id = ? ORDER BY created_at DESC",
                (agent_id,),
            ).fetchall()
        return [
            AgentVersionRecord(
                agent_version_id=str(r["agent_version_id"]),
                agent_id=str(r["agent_id"]),
                version=str(r["version"]),
                manifest_json=str(r["manifest_json"]),
                manifest_checksum=str(r["manifest_checksum"]),
                status=str(r["status"]),
                created_at=str(r["created_at"]),
                superseded_at=str(r["superseded_at"]) if r["superseded_at"] else None,
            )
            for r in rows
        ]

    def set_agent_enabled(self, *, agent_id: str, enabled: bool) -> AgentDefinitionRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_agent_enable_states
                SET enabled = ?, revision = revision + 1, updated_at = ?
                WHERE agent_id = ?
                """,
                (1 if enabled else 0, now, agent_id),
            )
            conn.execute(
                """
                UPDATE sovereign_agent_definitions
                SET status = ?, updated_at = ?
                WHERE agent_id = ?
                """,
                ("enabled" if enabled else "disabled", now, agent_id),
            )
            conn.commit()
        return self.get_agent(agent_id)

    def list_skills(self) -> list[SkillDefinitionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT d.*, v.manifest_json, v.manifest_checksum
                FROM sovereign_skill_definitions d
                LEFT JOIN sovereign_skill_versions v ON v.skill_id = d.skill_id AND v.version = d.current_version
                ORDER BY d.skill_id ASC
                """
            ).fetchall()
        return [self._row_to_skill(r) for r in rows]

    def get_skill(self, skill_id: str) -> SkillDefinitionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT d.*, v.manifest_json, v.manifest_checksum
                FROM sovereign_skill_definitions d
                LEFT JOIN sovereign_skill_versions v ON v.skill_id = d.skill_id AND v.version = d.current_version
                WHERE d.skill_id = ?
                """,
                (skill_id,),
            ).fetchone()
        return self._row_to_skill(row) if row is not None else None

    def list_skill_versions(self, skill_id: str) -> list[SkillVersionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_skill_versions WHERE skill_id = ? ORDER BY created_at DESC",
                (skill_id,),
            ).fetchall()
        return [
            SkillVersionRecord(
                skill_version_id=str(r["skill_version_id"]),
                skill_id=str(r["skill_id"]),
                version=str(r["version"]),
                manifest_json=str(r["manifest_json"]),
                manifest_checksum=str(r["manifest_checksum"]),
                status=str(r["status"]),
                created_at=str(r["created_at"]),
                superseded_at=str(r["superseded_at"]) if r["superseded_at"] else None,
            )
            for r in rows
        ]

    @staticmethod
    def _row_to_agent(row: sqlite3.Row) -> AgentDefinitionRecord:
        manifest = json.loads(str(row["manifest_json"])) if row["manifest_json"] else {}
        return AgentDefinitionRecord(
            agent_id=str(row["agent_id"]),
            display_name=str(row["display_name"]),
            description=str(row["description"]),
            agent_category=str(row["agent_category"]),  # type: ignore[arg-type]
            current_version=str(row["current_version"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            risk_level=str(row["risk_level"]),  # type: ignore[arg-type]
            human_review_policy=str(row["human_review_policy"]),  # type: ignore[arg-type]
            created_by=str(row["created_by"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            enabled=bool(row["enabled"]) if row["enabled"] is not None else False,
            enable_revision=int(row["enable_revision"]) if row["enable_revision"] is not None else 1,
            manifest=manifest,
            manifest_checksum=str(row["manifest_checksum"]) if row["manifest_checksum"] else "",
        )

    @staticmethod
    def _row_to_skill(row: sqlite3.Row) -> SkillDefinitionRecord:
        manifest = json.loads(str(row["manifest_json"])) if row["manifest_json"] else {}
        return SkillDefinitionRecord(
            skill_id=str(row["skill_id"]),
            display_name=str(row["display_name"]),
            description=str(row["description"]),
            skill_category=str(row["skill_category"]),
            current_version=str(row["current_version"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            risk_level=str(row["risk_level"]),  # type: ignore[arg-type]
            created_by=str(row["created_by"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            manifest=manifest,
            manifest_checksum=str(row["manifest_checksum"]) if row["manifest_checksum"] else "",
        )

    @staticmethod
    def _row_to_assignment(row: sqlite3.Row) -> AgentSkillAssignmentRecord:
        return AgentSkillAssignmentRecord(
            assignment_id=str(row["assignment_id"]),
            agent_id=str(row["agent_id"]),
            agent_version=str(row["agent_version"]),
            skill_id=str(row["skill_id"]),
            skill_version=str(row["skill_version"]),
            assignment_type=str(row["assignment_type"]),  # type: ignore[arg-type]
            enabled=bool(row["enabled"]),
            configuration=json.loads(str(row["configuration_json"])),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
