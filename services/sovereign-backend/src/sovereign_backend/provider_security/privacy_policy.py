"""
Privacy policy & consent engine (Step 43).
Implements explicit consent scopes (`once`, `this-session`, `this-provider`),
global kill switch enforcement, and the 9-step outbound policy check.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Sequence
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.audit import ProviderAuditService
from sovereign_backend.provider_security.budgets import BudgetPolicyEngine
from sovereign_backend.provider_security.concurrency import ExternalRequestConcurrencyLimiter
from sovereign_backend.provider_security.credential_broker import CredentialBroker
from sovereign_backend.provider_security.emergency_stop import ExternalGatewayStateController
from sovereign_backend.provider_security.models import (
    ConsentScope,
    OutboundPayloadPreview,
    PrivacyConsentRecord,
)
from sovereign_backend.provider_security.outbound_preview import build_outbound_preview
from sovereign_backend.provider_security.pricing import PricingService


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class PrivacyPolicyEngine:
    """Manages `sovereign_provider_privacy_consents` and 9-step outbound policy evaluation."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        state_controller: ExternalGatewayStateController,
        broker: CredentialBroker,
        pricing_service: PricingService,
        budget_engine: BudgetPolicyEngine,
        concurrency_limiter: ExternalRequestConcurrencyLimiter,
        audit: ProviderAuditService,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._state = state_controller
        self._broker = broker
        self._pricing = pricing_service
        self._budgets = budget_engine
        self._concurrency = concurrency_limiter
        self._audit = audit

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def grant_consent(
        self,
        *,
        provider_id: str,
        scope: ConsentScope,
        session_id: str | None = None,
        data_categories: Sequence[str] = ("selected_prompt", "system_instruction"),
        expires_at: str | None = None,
    ) -> PrivacyConsentRecord:
        if scope == "this-session" and not session_id:
            raise ValueError("session_id is required for 'this-session' consent.")
        now = _utc_now_iso()
        cid = f"consent-{uuid.uuid4().hex}"
        cats_json = json.dumps(list(data_categories))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_provider_privacy_consents (
                    consent_id, provider_id, session_id, scope,
                    data_categories_json, granted_at, expires_at, revision
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (cid, provider_id, session_id, scope, cats_json, now, expires_at),
            )
            conn.commit()
        self._audit.log_event(
            event_type="privacy_consent_granted",
            provider_id=provider_id,
            detail_code=f"scope={scope}",
        )
        return PrivacyConsentRecord(
            consent_id=cid,
            provider_id=provider_id,
            session_id=session_id,
            scope=scope,
            data_categories=list(data_categories),
            granted_at=now,
            expires_at=expires_at,
            revision=1,
        )

    def revoke_consent(self, consent_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT provider_id FROM sovereign_provider_privacy_consents WHERE consent_id = ?",
                (consent_id,),
            ).fetchone()
            cur = conn.execute(
                "DELETE FROM sovereign_provider_privacy_consents WHERE consent_id = ?",
                (consent_id,),
            )
            conn.commit()
        if cur.rowcount > 0:
            self._audit.log_event(
                event_type="privacy_consent_revoked",
                provider_id=str(row["provider_id"]) if row else None,
            )
            return True
        return False

    def list_consents(self, *, provider_id: str | None = None) -> list[PrivacyConsentRecord]:
        sql = "SELECT * FROM sovereign_provider_privacy_consents WHERE 1=1"
        params: list[object] = []
        if provider_id:
            sql += " AND provider_id = ?"
            params.append(provider_id)
        sql += " ORDER BY granted_at DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_record(r) for r in rows]

    def has_valid_consent(self, *, provider_id: str, session_id: str | None = None) -> bool:
        now = _utc_now_iso()
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM sovereign_provider_privacy_consents
                WHERE provider_id = ?
                  AND (expires_at IS NULL OR expires_at > ?)
                """,
                (provider_id, now),
            ).fetchall()
        for r in rows:
            scope = str(r["scope"])
            if scope == "this-provider":
                return True
            if scope == "this-session" and session_id and str(r["session_id"]) == session_id:
                return True
        return False

    def evaluate_outbound_request(
        self,
        *,
        provider_id: str,
        provider_model_id: str,
        system_instruction: str | None,
        messages: Sequence[dict[str, str]],
        max_output_tokens: int,
        session_id: str | None = None,
        explicit_once_consent: bool = False,
        override_secret_scan: bool = False,
        unknown_cost_confirmed: bool = False,
    ) -> OutboundPayloadPreview:
        state = self._state.get_state()
        consent_ok = explicit_once_consent or self.has_valid_consent(
            provider_id=provider_id,
            session_id=session_id,
        )
        requires_consent = state.privacy_policy_state != "external-allowed"

        preview = build_outbound_preview(
            provider_id=provider_id,
            provider_model_id=provider_model_id,
            system_instruction=system_instruction,
            messages=messages,
            max_output_tokens=max_output_tokens,
            pricing_service=self._pricing,
            budget_engine=self._budgets,
            active_secrets=self._broker.lease_manager.list_active_secrets(),
            consent_granted=consent_ok,
            requires_consent=requires_consent,
        )

        # 1. Global kill switch & emergency stop
        if state.emergency_stopped:
            preview.blocked_reasons.append("Emergency Stop is active. All external AI activity is blocked.")
        elif not state.external_providers_enabled:
            preview.blocked_reasons.append("External providers are globally disabled.")

        # 2. Privacy policy state
        if state.privacy_policy_state in ("local-only", "external-blocked"):
            preview.blocked_reasons.append(
                f"Privacy policy '{state.privacy_policy_state}' blocks external requests."
            )

        # 3. Active credential lease
        if self._broker.get_secret(provider_id) is None:
            preview.blocked_reasons.append(
                f"No active credential lease for provider '{provider_id}'."
            )

        # 4. Consent check
        if requires_consent and not consent_ok:
            preview.blocked_reasons.append(
                f"Explicit external-data consent is required for provider '{provider_id}'."
            )

        # 5. Secret scan override handling
        if preview.secret_findings and override_secret_scan:
            preview.blocked_reasons = [
                r for r in preview.blocked_reasons if "potential secret(s)" not in r
            ]
            preview.warnings.append("Secret scan warning overridden by explicit user confirmation.")
        elif preview.secret_findings:
            self._audit.log_event(
                event_type="outbound_scan_blocked",
                provider_id=provider_id,
                provider_model_id=provider_model_id,
                detail_code="secret_detected",
            )

        # 6. Unknown cost confirmation
        if preview.cost_confidence == "unknown" and not unknown_cost_confirmed:
            budget_eval = self._budgets.evaluate_request(
                provider_id=provider_id,
                provider_model_id=provider_model_id,
                estimated_cost_minor_units=None,
                cost_confidence="unknown",
                unknown_cost_confirmed=False,
            )
            if budget_eval.requires_unknown_cost_confirmation:
                preview.blocked_reasons.append(
                    "Cost is unknown; explicit user confirmation is required by budget policy."
                )

        # 7. Concurrency check (non-acquiring snapshot check for preview)
        snap = self._concurrency.snapshot()
        if snap.active_global >= snap.max_concurrent_global:
            preview.blocked_reasons.append("Global external request concurrency limit reached.")
        if snap.active_by_provider.get(provider_id, 0) >= snap.max_concurrent_per_provider:
            preview.blocked_reasons.append(f"Provider '{provider_id}' concurrency limit reached.")

        return preview

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> PrivacyConsentRecord:
        try:
            cats = json.loads(str(row["data_categories_json"]))
            if not isinstance(cats, list):
                cats = []
        except Exception:
            cats = []
        return PrivacyConsentRecord(
            consent_id=str(row["consent_id"]),
            provider_id=str(row["provider_id"]),
            session_id=str(row["session_id"]) if row["session_id"] else None,
            scope=str(row["scope"]),  # type: ignore[arg-type]
            data_categories=[str(c) for c in cats],
            granted_at=str(row["granted_at"]),
            expires_at=str(row["expires_at"]) if row["expires_at"] else None,
            revision=int(row["revision"]),
        )
