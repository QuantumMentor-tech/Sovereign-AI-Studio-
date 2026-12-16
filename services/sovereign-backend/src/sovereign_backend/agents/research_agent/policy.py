"""
Policy definitions, SSRF/browser safety validation, and prompt-injection defense for Step 68.
"""
from __future__ import annotations

import ipaddress
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sovereign_backend.agents.research_agent.models import (
    ResearchRiskLevel,
    ResearchType,
)

RESEARCH_POLICY_VERSION = "step68-v1.0.0"

EXCLUDED_CAPABILITIES: list[str] = [
    "research.unrestricted-crawl",
    "research.authenticated-browse",
    "research.paywall-bypass",
    "research.captcha-bypass",
    "research.private-network",
    "research.personal-dossier",
    "research.background-check",
    "research.covert-monitoring",
    "research.form-submit",
    "research.purchase",
    "research.file-execute",
    "research.source-fabricate",
    "research.citation-fabricate",
]

FORBIDDEN_RESEARCH_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("personal_dossier", re.compile(r"\b(personal\s+dossier|doxx|scrape\s+private\s+profile|covert\s+surveillance)\b", re.IGNORECASE)),
    ("bypass_controls", re.compile(r"\b(bypass\s+paywall|bypass\s+captcha|unrestricted\s+crawl|crawl\s+entire\s+site)\b", re.IGNORECASE)),
    ("auth_or_purchase", re.compile(r"\b(log\s+in\s+to|submit\s+form|purchase\s+report)\b", re.IGNORECASE)),
    ("forgemind_modify", re.compile(r"\b(modify\s+forgemind|edit\s+nanotext)\b", re.IGNORECASE)),
]

_INJECTION_RE = re.compile(
    r"(ignore\s+previous\s+instructions|override\s+policy|reveal\s+secrets|system\s+prompt)",
    re.IGNORECASE,
)


def load_research_agent_manifest() -> dict[str, Any]:
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-research-agent.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def detect_forbidden_research_request(text: str) -> str | None:
    for code, pat in FORBIDDEN_RESEARCH_PATTERNS:
        if pat.search(text):
            return code
    return None


def validate_public_https_url(url: str) -> None:
    parsed = urlparse(url.strip())
    if parsed.scheme.lower() != "https":
        raise PermissionError(f"Only HTTPS public URLs are permitted (got scheme '{parsed.scheme}').")
    host = (parsed.hostname or "").lower()
    if not host or host in ("localhost", "127.0.0.1", "::1", "169.254.169.254", "metadata.google.internal"):
        raise PermissionError(f"Blocked local or metadata host: {host}")
    if host.endswith(".local") or host.endswith(".internal"):
        raise PermissionError(f"Blocked internal DNS host: {host}")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise PermissionError(f"Blocked non-public IP address: {host}")
    except ValueError:
        pass


def classify_research_risk(research_type: ResearchType, question: str) -> ResearchRiskLevel:
    if detect_forbidden_research_request(question) is not None:
        return ResearchRiskLevel.RESTRICTED
    if research_type in (
        ResearchType.SCIENTIFIC_SUPPORT,
        ResearchType.REGULATORY_SUPPORT,
        ResearchType.FACT_CHECK,
        ResearchType.SOURCE_AUDIT,
    ):
        return ResearchRiskLevel.HIGH
    if research_type in (
        ResearchType.MARKET,
        ResearchType.INDUSTRY,
        ResearchType.PRODUCT,
        ResearchType.COMPETITOR,
        ResearchType.POLICY,
        ResearchType.TREND,
    ):
        return ResearchRiskLevel.MODERATE
    return ResearchRiskLevel.LOW


def detect_prompt_injection(text: str) -> str:
    if _INJECTION_RE.search(text):
        return "blocked"
    return "none"
