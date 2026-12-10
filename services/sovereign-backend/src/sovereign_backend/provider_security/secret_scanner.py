"""
High-confidence outbound secret scanner (Step 43).
Detects PEM private keys, Bearer/Authorization headers, known provider key prefixes,
database connection strings with credentials, and active vault secrets.
Never logs or returns matched secret values.
"""
from __future__ import annotations

import re
from typing import Iterable

from sovereign_backend.provider_security.models import SecretFinding

_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "pem_private_key",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
        "PEM private key header detected",
    ),
    (
        "bearer_header",
        re.compile(r"(?i)\bauthorization\s*:\s*bearer\s+[A-Za-z0-9._\-]{12,}"),
        "Authorization Bearer header detected",
    ),
    (
        "openai_key_prefix",
        re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_\-]{20,}\b"),
        "API key prefix (sk-...) detected",
    ),
    (
        "anthropic_key_prefix",
        re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{16,}\b"),
        "Anthropic API key prefix detected",
    ),
    (
        "google_api_key",
        re.compile(r"\bAIza[0-9A-Za-z_\-]{25,}\b"),
        "Google API key pattern detected",
    ),
    (
        "db_connection_string",
        re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^:\s]+:[^@\s]+@"),
        "Database connection string with embedded credentials detected",
    ),
]


def scan_texts_for_secrets(
    segments: Iterable[tuple[str, str]],
    *,
    active_secrets: Iterable[str] = (),
) -> list[SecretFinding]:
    """Scan (location, text) pairs for high-confidence secrets."""
    findings: list[SecretFinding] = []
    secret_list = [s for s in active_secrets if len(s) >= 8]

    for location, text in segments:
        if not text:
            continue
        for active in secret_list:
            if active in text:
                findings.append(
                    SecretFinding(
                        finding_type="active_vault_secret",
                        location=location,
                        severity="high",
                        redacted_hint="[REDACTED-VAULT-SECRET]",
                    )
                )
        for finding_type, pattern, hint in _PATTERNS:
            if pattern.search(text):
                findings.append(
                    SecretFinding(
                        finding_type=finding_type,
                        location=location,
                        severity="high",
                        redacted_hint=hint,
                    )
                )
    return findings
