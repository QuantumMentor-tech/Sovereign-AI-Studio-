"""
Provider Security, Privacy, Cost, and Usage Controls package (Step 43).
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from sovereign_backend.provider_security.audit import ProviderAuditService
from sovereign_backend.provider_security.budgets import BudgetPolicyEngine
from sovereign_backend.provider_security.concurrency import ExternalRequestConcurrencyLimiter
from sovereign_backend.provider_security.credential_broker import CredentialBroker
from sovereign_backend.provider_security.emergency_stop import ExternalGatewayStateController
from sovereign_backend.provider_security.pricing import PricingService
from sovereign_backend.provider_security.privacy_policy import PrivacyPolicyEngine
from sovereign_backend.provider_security.usage_ledger import UsageLedgerService


class ProviderSecurityService:
    """Unified facade for Step 43 credential, privacy, usage, pricing, budget, and emergency-stop controls."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        cancel_inflight_callback: Callable[[], int] | None = None,
    ) -> None:
        self.db_path = Path(db_path)
        self.audit = ProviderAuditService(self.db_path, busy_timeout_ms=busy_timeout_ms)
        self.broker = CredentialBroker(self.db_path, busy_timeout_ms=busy_timeout_ms)
        self.pricing = PricingService(self.db_path, busy_timeout_ms=busy_timeout_ms)
        self.usage_ledger = UsageLedgerService(self.db_path, busy_timeout_ms=busy_timeout_ms)
        self.budgets = BudgetPolicyEngine(
            self.db_path,
            busy_timeout_ms=busy_timeout_ms,
            usage_ledger=self.usage_ledger,
        )
        self.concurrency = ExternalRequestConcurrencyLimiter()
        self.state_controller = ExternalGatewayStateController(
            self.db_path,
            busy_timeout_ms=busy_timeout_ms,
            broker=self.broker,
            audit=self.audit,
            cancel_inflight_callback=cancel_inflight_callback,
        )
        self.privacy_policy = PrivacyPolicyEngine(
            self.db_path,
            busy_timeout_ms=busy_timeout_ms,
            state_controller=self.state_controller,
            broker=self.broker,
            pricing_service=self.pricing,
            budget_engine=self.budgets,
            concurrency_limiter=self.concurrency,
            audit=self.audit,
        )

    def shutdown(self) -> None:
        """Clear all in-memory credential secrets on backend shutdown."""
        self.broker.clear_all_in_memory()


__all__ = [
    "BudgetPolicyEngine",
    "CredentialBroker",
    "ExternalGatewayStateController",
    "ExternalRequestConcurrencyLimiter",
    "PricingService",
    "PrivacyPolicyEngine",
    "ProviderAuditService",
    "ProviderSecurityService",
    "UsageLedgerService",
]
