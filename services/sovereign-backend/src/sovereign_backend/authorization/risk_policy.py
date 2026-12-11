"""
Risk Policy evaluator for Step 48.
Critical risk is always denied; high risk requires explicit confirmation and 5-min TTL.
"""
from __future__ import annotations


def get_ttl_seconds_for_risk(*, risk_level: str, is_external: bool) -> int:
    if risk_level == "high":
        return 300  # 5 minutes
    if is_external:
        return 600  # 10 minutes
    return 900  # 15 minutes


def is_risk_allowed(risk_level: str) -> bool:
    return risk_level != "critical"
