"""
SQLite repository for Phase 8 Step 48 Authorization, Approval Gates, Grants, and Revocations.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.authorization.models import (
    APPROVAL_POLICY_VERSION,
    ApprovalRequestRecord,
    ApprovalScope,
    ApprovalState,
    AuthorizationGrantRecord,
    AuthorizationSubject,
    GrantStatus,
    PERMISSION_REGISTRY_VERSION,
    PROVIDER_POLICY_VERSION,
    PermissionResolutionResult,
    RISK_POLICY_VERSION,
    ResourceScope,
)
from sovereign_backend.authorization.revocation import make_revocation_tuple
from sovereign_backend.database.connection import open_connection


class AuthorizationRepository:
    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def ensure_current_policy_version(self) -> str:
        pid = f"polver-{PERMISSION_REGISTRY_VERSION}-{APPROVAL_POLICY_VERSION}-{RISK_POLICY_VERSION}-{PROVIDER_POLICY_VERSION}"
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO sovereign_permission_policy_versions (
                    policy_version_id, permission_registry_version,
                    approval_policy_version, risk_policy_version,
                    provider_policy_version, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    pid,
                    PERMISSION_REGISTRY_VERSION,
                    APPROVAL_POLICY_VERSION,
                    RISK_POLICY_VERSION,
                    PROVIDER_POLICY_VERSION,
                    now,
                ),
            )
            conn.commit()
        return pid

    def save_permission_requirement(
        self,
        *,
        plan_step_id: str,
        selection_decision_id: str,
        res: PermissionResolutionResult,
    ) -> str:
        rid = f"preq-{uuid.uuid4().hex}"
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_permission_requirements (
                    requirement_id, plan_step_id, selection_decision_id,
                    required_permissions_json, optional_permissions_json,
                    unavailable_permissions_json, blocked_permissions_json,
                    resource_scopes_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rid,
                    plan_step_id,
                    selection_decision_id,
                    json.dumps(res.required_permissions),
                    json.dumps(res.optional_permissions),
                    json.dumps(res.unavailable_permissions),
                    json.dumps(res.blocked_permissions),
                    json.dumps(
                        [
                            {
                                "resource_kind": s.resource_kind,
                                "resource_id": s.resource_id,
                                "ownership_constraint": s.ownership_constraint,
                                "access_boundary": s.access_boundary,
                            }
                            for s in res.resource_scopes
                        ]
                    ),
                    now,
                ),
            )
            conn.commit()
        return rid

    def save_approval_request(self, req: ApprovalRequestRecord) -> ApprovalRequestRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_approval_requests (
                    approval_request_id, plan_id, plan_revision, plan_step_id,
                    selection_decision_id, agent_id, agent_version, skill_id,
                    skill_version, gate_kind, risk_level, approval_scope, status,
                    safe_action_summary, data_categories_json, target_summary,
                    cost_summary, permission_summary, conditions_json,
                    expires_at, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    req.approval_request_id,
                    req.plan_id,
                    req.plan_revision,
                    req.plan_step_id,
                    req.selection_decision_id,
                    req.agent_id,
                    req.agent_version,
                    req.skill_id,
                    req.skill_version,
                    req.gate_kind,
                    req.risk_level,
                    req.approval_scope,
                    req.status,
                    req.safe_action_summary,
                    json.dumps(req.data_categories),
                    req.target_summary,
                    req.cost_summary,
                    req.permission_summary,
                    json.dumps(req.conditions),
                    req.expires_at,
                    req.revision,
                    req.created_at,
                    req.updated_at,
                ),
            )
            conn.commit()
        return req

    def get_approval_request(self, approval_request_id: str) -> ApprovalRequestRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_approval_requests WHERE approval_request_id = ?",
                (approval_request_id,),
            ).fetchone()
        return self._row_to_approval_request(row) if row is not None else None

    def list_approval_requests(
        self,
        *,
        status: str | None = None,
        gate_kind: str | None = None,
        plan_id: str | None = None,
        agent_id: str | None = None,
        limit: int = 50,
    ) -> list[ApprovalRequestRecord]:
        sql = "SELECT * FROM sovereign_approval_requests WHERE 1=1"
        params: list[object] = []
        if status:
            sql += " AND status = ?"
            params.append(status)
        if gate_kind:
            sql += " AND gate_kind = ?"
            params.append(gate_kind)
        if plan_id:
            sql += " AND plan_id = ?"
            params.append(plan_id)
        if agent_id:
            sql += " AND agent_id = ?"
            params.append(agent_id)
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 200)))
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_approval_request(r) for r in rows]

    def list_approvals_for_step(self, plan_step_id: str) -> list[ApprovalRequestRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_approval_requests WHERE plan_step_id = ? ORDER BY created_at ASC",
                (plan_step_id,),
            ).fetchall()
        return [self._row_to_approval_request(r) for r in rows]

    def update_approval_decision(
        self,
        *,
        approval_request_id: str,
        new_status: ApprovalState,
        approval_scope: ApprovalScope,
        conditions: dict[str, object],
        policy_version_id: str,
        expected_revision: int,
    ) -> ApprovalRequestRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_approval_requests
                SET status = ?, approval_scope = ?, conditions_json = ?,
                    revision = revision + 1, updated_at = ?
                WHERE approval_request_id = ? AND revision = ?
                """,
                (
                    new_status,
                    approval_scope,
                    json.dumps(conditions),
                    now,
                    approval_request_id,
                    expected_revision,
                ),
            )
            if cur.rowcount == 0:
                return None
            conn.execute(
                """
                INSERT INTO sovereign_approval_decisions (
                    approval_decision_id, approval_request_id, decision,
                    approval_scope, conditions_json, policy_version_id, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"adec-{uuid.uuid4().hex}",
                    approval_request_id,
                    new_status,
                    approval_scope,
                    json.dumps(conditions),
                    policy_version_id,
                    now,
                ),
            )
            if new_status == "revoked":
                conn.execute(
                    """
                    INSERT INTO sovereign_authorization_revocations (
                        revocation_id, target_kind, target_id, reason_code, revoked_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    make_revocation_tuple(
                        target_kind="approval_request",
                        target_id=approval_request_id,
                        reason_code="user_revoked_approval",
                    ),
                )
            conn.commit()
        return self.get_approval_request(approval_request_id)

    def save_grant(self, grant: AuthorizationGrantRecord) -> AuthorizationGrantRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_authorization_grants (
                    authorization_grant_id, approval_request_ids_json,
                    subject_kind, agent_id, agent_version, skill_id, skill_version,
                    plan_id, plan_revision, plan_step_id, selection_decision_id,
                    conditions_json, policy_version_id, status, single_use,
                    issued_at, expires_at, consumed_at, revision
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    grant.authorization_grant_id,
                    json.dumps(grant.approval_request_ids),
                    grant.subject.subject_kind,
                    grant.subject.agent_id,
                    grant.subject.agent_version,
                    grant.subject.skill_id,
                    grant.subject.skill_version,
                    grant.subject.plan_id,
                    grant.subject.plan_revision,
                    grant.subject.plan_step_id,
                    grant.subject.selection_decision_id,
                    json.dumps(grant.conditions),
                    grant.policy_version_id,
                    grant.status,
                    1 if grant.single_use else 0,
                    grant.issued_at,
                    grant.expires_at,
                    grant.consumed_at,
                    grant.revision,
                ),
            )
            for perm in grant.permissions:
                conn.execute(
                    """
                    INSERT INTO sovereign_authorization_grant_permissions (
                        grant_permission_id, authorization_grant_id, permission_action
                    ) VALUES (?, ?, ?)
                    """,
                    (f"gperm-{uuid.uuid4().hex}", grant.authorization_grant_id, perm),
                )
            for sc in grant.resource_scopes:
                conn.execute(
                    """
                    INSERT INTO sovereign_authorization_grant_scopes (
                        grant_scope_id, authorization_grant_id, resource_kind,
                        resource_id, ownership_constraint, access_boundary
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"gscp-{uuid.uuid4().hex}",
                        grant.authorization_grant_id,
                        sc.resource_kind,
                        sc.resource_id,
                        sc.ownership_constraint,
                        sc.access_boundary,
                    ),
                )
            conn.commit()
        loaded = self.get_grant(grant.authorization_grant_id)
        assert loaded is not None
        return loaded

    def get_grant(self, authorization_grant_id: str) -> AuthorizationGrantRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_authorization_grants WHERE authorization_grant_id = ?",
                (authorization_grant_id,),
            ).fetchone()
            if row is None:
                return None
            p_rows = conn.execute(
                "SELECT permission_action FROM sovereign_authorization_grant_permissions WHERE authorization_grant_id = ?",
                (authorization_grant_id,),
            ).fetchall()
            s_rows = conn.execute(
                "SELECT * FROM sovereign_authorization_grant_scopes WHERE authorization_grant_id = ?",
                (authorization_grant_id,),
            ).fetchall()
        return AuthorizationGrantRecord(
            authorization_grant_id=str(row["authorization_grant_id"]),
            approval_request_ids=json.loads(str(row["approval_request_ids_json"])),
            subject=AuthorizationSubject(
                subject_kind=str(row["subject_kind"]),  # type: ignore[arg-type]
                agent_id=str(row["agent_id"]),
                agent_version=str(row["agent_version"]),
                skill_id=str(row["skill_id"]),
                skill_version=str(row["skill_version"]),
                plan_id=str(row["plan_id"]),
                plan_revision=int(row["plan_revision"]),
                plan_step_id=str(row["plan_step_id"]),
                selection_decision_id=str(row["selection_decision_id"]),
            ),
            permissions=[str(r["permission_action"]) for r in p_rows],
            resource_scopes=[
                ResourceScope(
                    resource_kind=str(r["resource_kind"]),  # type: ignore[arg-type]
                    resource_id=str(r["resource_id"]),
                    ownership_constraint=str(r["ownership_constraint"]),
                    access_boundary=str(r["access_boundary"]),
                )
                for r in s_rows
            ],
            conditions=json.loads(str(row["conditions_json"])),
            policy_version_id=str(row["policy_version_id"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            single_use=bool(row["single_use"]),
            issued_at=str(row["issued_at"]),
            expires_at=str(row["expires_at"]),
            consumed_at=str(row["consumed_at"]) if row["consumed_at"] else None,
            revision=int(row["revision"]),
        )

    def update_grant_status(
        self,
        *,
        authorization_grant_id: str,
        new_status: GrantStatus,
        expected_revision: int | None = None,
        reason_code: str | None = None,
    ) -> AuthorizationGrantRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_authorization_grants
                    SET status = ?, consumed_at = CASE WHEN ? = 'consumed' THEN ? ELSE consumed_at END,
                        revision = revision + 1
                    WHERE authorization_grant_id = ? AND revision = ?
                    """,
                    (new_status, new_status, now, authorization_grant_id, expected_revision),
                )
            else:
                cur = conn.execute(
                    """
                    UPDATE sovereign_authorization_grants
                    SET status = ?, consumed_at = CASE WHEN ? = 'consumed' THEN ? ELSE consumed_at END,
                        revision = revision + 1
                    WHERE authorization_grant_id = ?
                    """,
                    (new_status, new_status, now, authorization_grant_id),
                )
            if cur.rowcount == 0:
                return None
            if new_status in ("revoked", "invalid"):
                conn.execute(
                    """
                    INSERT INTO sovereign_authorization_revocations (
                        revocation_id, target_kind, target_id, reason_code, revoked_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    make_revocation_tuple(
                        target_kind="authorization_grant",
                        target_id=authorization_grant_id,
                        reason_code=reason_code or f"grant_{new_status}",
                    ),
                )
            conn.commit()
        return self.get_grant(authorization_grant_id)

    @staticmethod
    def _row_to_approval_request(row: sqlite3.Row) -> ApprovalRequestRecord:
        return ApprovalRequestRecord(
            approval_request_id=str(row["approval_request_id"]),
            plan_id=str(row["plan_id"]),
            plan_revision=int(row["plan_revision"]),
            plan_step_id=str(row["plan_step_id"]),
            selection_decision_id=str(row["selection_decision_id"]),
            agent_id=str(row["agent_id"]),
            agent_version=str(row["agent_version"]),
            skill_id=str(row["skill_id"]),
            skill_version=str(row["skill_version"]),
            gate_kind=str(row["gate_kind"]),  # type: ignore[arg-type]
            risk_level=str(row["risk_level"]),
            approval_scope=str(row["approval_scope"]),  # type: ignore[arg-type]
            status=str(row["status"]),  # type: ignore[arg-type]
            safe_action_summary=str(row["safe_action_summary"]),
            data_categories=json.loads(str(row["data_categories_json"])),
            target_summary=str(row["target_summary"]),
            cost_summary=str(row["cost_summary"]),
            permission_summary=str(row["permission_summary"]),
            conditions=json.loads(str(row["conditions_json"])),
            expires_at=str(row["expires_at"]),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
