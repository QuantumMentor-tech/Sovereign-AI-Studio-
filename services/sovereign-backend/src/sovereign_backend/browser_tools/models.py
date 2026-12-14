"""
Domain models, limits, and state definitions for Step 55: Browser and Research Tools.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

BROWSER_MODES: frozenset[str] = frozenset({"static-fetch", "rendered-browser"})

SESSION_STATES: frozenset[str] = frozenset({
    "created",
    "validating",
    "active",
    "cancelling",
    "cancelled",
    "completed",
    "failed",
    "timed-out",
})

ALLOWED_HTTP_METHODS: frozenset[str] = frozenset({"GET", "HEAD"})

MAX_URL_LENGTH = 4096
MAX_REDIRECTS = 5
CONNECT_TIMEOUT_SECONDS = 10
HEADER_TIMEOUT_SECONDS = 30
STATIC_FETCH_TIMEOUT_SECONDS = 60
RENDERED_PAGE_TIMEOUT_SECONDS = 90
MAX_RESPONSE_BODY_BYTES = 5 * 1024 * 1024  # 5 MiB
MAX_EXTRACTED_TEXT_BYTES = 1 * 1024 * 1024  # 1 MiB
MAX_LINKS_PER_PAGE = 2000
MAX_TITLE_LENGTH = 500
CACHE_LIFETIME_SECONDS = 900  # 15 minutes
MAX_CACHED_METADATA_RECORDS = 1000
MAX_CONCURRENT_GLOBAL_REQUESTS = 4
MAX_CONCURRENT_PER_ORIGIN = 1
MIN_DELAY_PER_ORIGIN_SECONDS = 1.0
MAX_PAGES_PER_RESEARCH_RUN = 20
DEFAULT_MAX_PAGES_PER_ORIGIN_PER_DAY = 100
BROWSER_POLICY_VERSION = "1.0.0"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class UrlInspectionResult:
    valid: bool
    normalized_url: str | None
    display_url: str | None
    hostname: str | None
    scheme: str | None
    port: int | None
    http_warning: bool
    blocked_reason: str | None
    policy_version: str = BROWSER_POLICY_VERSION

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "normalized_url": self.normalized_url,
            "display_url": self.display_url,
            "hostname": self.hostname,
            "scheme": self.scheme,
            "port": self.port,
            "http_warning": self.http_warning,
            "blocked_reason": self.blocked_reason,
            "policy_version": self.policy_version,
            "cookie_policy": "no-persistent-cookies",
            "download_policy": "blocked",
            "javascript_policy": "disabled-in-static-fetch",
            "max_redirects": MAX_REDIRECTS,
        }


@dataclass
class BrowserSessionRecord:
    browser_session_id: str
    mode: str
    trace_id: str | None
    execution_run_id: str | None
    authorization_grant_id: str
    state: str
    request_count: int
    origin_count: int
    max_pages: int
    max_origins: int
    started_at: str
    updated_at: str
    completed_at: str | None
    revision: int

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "browser_session_id": self.browser_session_id,
            "mode": self.mode,
            "trace_id": self.trace_id,
            "execution_run_id": self.execution_run_id,
            "authorization_grant_id": self.authorization_grant_id,
            "state": self.state,
            "request_count": self.request_count,
            "origin_count": self.origin_count,
            "max_pages": self.max_pages,
            "max_origins": self.max_origins,
            "started_at": self.started_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
            "revision": self.revision,
        }


@dataclass
class BrowserRequestRecord:
    request_id: str
    browser_session_id: str
    normalized_url: str
    hostname: str
    scheme: str
    port: int
    method: str
    status_code: int | None
    content_type: str | None
    content_length: int | None
    content_digest: str | None
    robots_state: str
    outcome: str
    failure_code: str | None
    created_at: str

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "request_id": self.request_id,
            "browser_session_id": self.browser_session_id,
            "normalized_url": self.normalized_url,
            "hostname": self.hostname,
            "scheme": self.scheme,
            "port": self.port,
            "method": self.method,
            "status_code": self.status_code,
            "content_type": self.content_type,
            "content_length": self.content_length,
            "content_digest": self.content_digest,
            "robots_state": self.robots_state,
            "outcome": self.outcome,
            "failure_code": self.failure_code,
            "created_at": self.created_at,
        }
