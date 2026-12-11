"""
Deterministic sensitivity assessment (Step 44).
Reuses Step 43 secret & local-path scanners plus regulated/confidential heuristics.
"""
from __future__ import annotations

from dataclasses import dataclass

from sovereign_backend.orchestration.models import SensitivityCategory
from sovereign_backend.provider_security.path_scanner import scan_texts_for_local_paths
from sovereign_backend.provider_security.secret_scanner import scan_texts_for_secrets

_REGULATED_KEYWORDS = (
    "ssn",
    "social security",
    "medical record",
    "patient diagnosis",
    "hipaa",
    "credit card",
    "bank account",
    "iban",
    "passport number",
    "tax return",
    "legal contract",
    "nda",
)

_CONFIDENTIAL_KEYWORDS = (
    "confidential",
    "proprietary",
    "internal only",
    "trade secret",
    "unpublished",
    "salary",
    "payroll",
)

_PERSONAL_KEYWORDS = (
    "my diary",
    "my personal",
    "my family",
    "private message",
    "my resume",
)


@dataclass(slots=True)
class SensitivityAssessment:
    category: SensitivityCategory
    has_secret_findings: bool
    has_local_paths: bool
    warning_codes: list[str]


def assess_sensitivity(
    request_text: str,
    *,
    active_secrets: tuple[str, ...] = (),
) -> SensitivityAssessment:
    lower = request_text.lower()
    warnings: list[str] = []

    secret_findings = scan_texts_for_secrets(
        [("task_request", request_text)],
        active_secrets=active_secrets,
    )
    path_findings = scan_texts_for_local_paths([("task_request", request_text)])

    if secret_findings or any(
        kw in lower
        for kw in ("api key", "api_key", "private key", "password=", "bearer ", "secret token")
    ):
        warnings.append("credential_like_content_detected")
        if path_findings:
            warnings.append("local_filesystem_path_detected")
        return SensitivityAssessment(
            category="credential-like",
            has_secret_findings=True,
            has_local_paths=bool(path_findings),
            warning_codes=warnings,
        )

    if any(kw in lower for kw in _REGULATED_KEYWORDS):
        warnings.append("regulated_or_high_risk_content_detected")
        return SensitivityAssessment(
            category="regulated-or-high-risk",
            has_secret_findings=False,
            has_local_paths=bool(path_findings),
            warning_codes=warnings,
        )

    if path_findings:
        warnings.append("local_filesystem_path_detected")
        return SensitivityAssessment(
            category="confidential",
            has_secret_findings=False,
            has_local_paths=True,
            warning_codes=warnings,
        )

    if any(kw in lower for kw in _CONFIDENTIAL_KEYWORDS):
        return SensitivityAssessment(
            category="confidential",
            has_secret_findings=False,
            has_local_paths=False,
            warning_codes=warnings,
        )

    if any(kw in lower for kw in _PERSONAL_KEYWORDS):
        return SensitivityAssessment(
            category="personal",
            has_secret_findings=False,
            has_local_paths=False,
            warning_codes=warnings,
        )

    if len(request_text) < 12:
        return SensitivityAssessment(
            category="unknown",
            has_secret_findings=False,
            has_local_paths=False,
            warning_codes=warnings,
        )

    return SensitivityAssessment(
        category="internal",
        has_secret_findings=False,
        has_local_paths=False,
        warning_codes=warnings,
    )
