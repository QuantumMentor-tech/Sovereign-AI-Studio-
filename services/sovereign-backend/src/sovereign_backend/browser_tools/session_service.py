"""
Browser session orchestration, URL inspection, bounded fetching, extraction,
rate limiting, and cancellation service for Step 55.
"""
from __future__ import annotations

import asyncio
import uuid
from pathlib import Path
from typing import Any

from sovereign_backend.browser_tools.html_extraction import parse_html_document
from sovereign_backend.browser_tools.link_extraction import extract_safe_links
from sovereign_backend.browser_tools.models import (
    BROWSER_MODES,
    MAX_PAGES_PER_RESEARCH_RUN,
    BrowserRequestRecord,
    BrowserSessionRecord,
    UrlInspectionResult,
    utc_now_iso,
)
from sovereign_backend.browser_tools.network_guard import NetworkGuard
from sovereign_backend.browser_tools.rate_limits import OriginRateLimiter
from sovereign_backend.browser_tools.readable_text import extract_readable_text
from sovereign_backend.browser_tools.rendered_browser import RenderedBrowserAdapter
from sovereign_backend.browser_tools.repository import BrowserToolsRepository
from sovereign_backend.browser_tools.robots_policy import RobotsPolicyService
from sovereign_backend.browser_tools.static_fetch import StaticFetchAdapter


class BrowserSessionService:
    def __init__(
        self,
        db_path: str | Path,
        *,
        guard: NetworkGuard | None = None,
        fetch_adapter: StaticFetchAdapter | None = None,
        rendered_adapter: RenderedBrowserAdapter | None = None,
        rate_limiter: OriginRateLimiter | None = None,
        robots_policy: RobotsPolicyService | None = None,
    ) -> None:
        self.repo = BrowserToolsRepository(db_path)
        self.guard = guard or NetworkGuard()
        self.fetch_adapter = fetch_adapter or StaticFetchAdapter(guard=self.guard)
        self.rendered_adapter = rendered_adapter or RenderedBrowserAdapter()
        self.rate_limiter = rate_limiter or OriginRateLimiter()
        self.robots_policy = robots_policy or RobotsPolicyService()
        self._active_tasks: dict[str, asyncio.Task[Any]] = {}

    def recover_on_startup(self) -> int:
        return self.repo.recover_active_sessions_on_startup(utc_now_iso())

    def inspect_url(self, raw_url: str, *, allow_http: bool = False) -> UrlInspectionResult:
        return self.guard.inspect_url(raw_url, allow_http=allow_http)

    def create_session(
        self,
        *,
        mode: str = "static-fetch",
        authorization_grant_id: str,
        trace_id: str | None = None,
        execution_run_id: str | None = None,
        max_pages: int = MAX_PAGES_PER_RESEARCH_RUN,
        max_origins: int = 10,
    ) -> BrowserSessionRecord:
        if mode not in BROWSER_MODES:
            raise ValueError(f"Unsupported browser mode '{mode}'.")
        if mode == "rendered-browser" and not self.rendered_adapter.probe().available:
            raise RuntimeError("Rendered browser mode is unavailable on this system.")
        if not authorization_grant_id or not authorization_grant_id.strip():
            raise PermissionError("authorization_grant_id is required for external browsing.")
        now = utc_now_iso()
        sess = BrowserSessionRecord(
            browser_session_id=f"bsess_{uuid.uuid4().hex[:12]}",
            mode=mode,
            trace_id=trace_id,
            execution_run_id=execution_run_id,
            authorization_grant_id=authorization_grant_id,
            state="created",
            request_count=0,
            origin_count=0,
            max_pages=min(max(1, max_pages), MAX_PAGES_PER_RESEARCH_RUN),
            max_origins=min(max(1, max_origins), 20),
            started_at=now,
            updated_at=now,
            completed_at=None,
            revision=1,
        )
        self.repo.create_session(sess)
        return sess

    def cancel_session(self, session_id: str) -> BrowserSessionRecord:
        sess = self.repo.get_session(session_id)
        if sess is None:
            raise LookupError(f"Browser session '{session_id}' not found.")
        if sess.state in {"completed", "failed", "cancelled", "timed-out"}:
            return sess
        task = self._active_tasks.get(session_id)
        if task is not None and not task.done():
            task.cancel()
        now = utc_now_iso()
        sess.state = "cancelled"
        sess.updated_at = now
        sess.completed_at = now
        self.repo.update_session(sess)
        return self.repo.get_session(session_id) or sess

    async def fetch_and_extract(
        self,
        *,
        session_id: str,
        url: str,
        method: str = "GET",
        allow_http: bool = False,
        robots_text_override: str | None = None,
    ) -> dict[str, Any]:
        sess = self.repo.get_session(session_id)
        if sess is None:
            raise LookupError(f"Browser session '{session_id}' not found.")
        if sess.state == "cancelled":
            raise PermissionError("Browser session is cancelled.")
        if sess.request_count >= sess.max_pages:
            raise PermissionError(f"Session page budget ({sess.max_pages}) exhausted.")

        now = utc_now_iso()
        sess.state = "active"
        sess.updated_at = now
        self.repo.update_session(sess)

        inspection = self.inspect_url(url, allow_http=allow_http)
        if not inspection.valid or not inspection.normalized_url or not inspection.hostname or not inspection.scheme or not inspection.port:
            raise PermissionError(inspection.blocked_reason or "URL failed policy inspection.")

        origin = f"{inspection.scheme}://{inspection.hostname}"
        robots_state = "unavailable"
        crawl_delay: float | None = None
        if robots_text_override is not None:
            robots_state, crawl_delay = self.robots_policy.evaluate_from_text(
                origin=origin,
                target_url=inspection.normalized_url,
                robots_text=robots_text_override,
            )
            if robots_state == "disallowed":
                raise PermissionError(f"Blocked by robots.txt for '{origin}'.")

        req_id = f"breq_{uuid.uuid4().hex[:12]}"
        await self.rate_limiter.acquire(origin, min_delay_override=crawl_delay)
        try:
            resp = await self.fetch_adapter.fetch(
                inspection.normalized_url,
                method=method,
                allow_http=allow_http,
            )
            self.repo.record_request(
                BrowserRequestRecord(
                    request_id=req_id,
                    browser_session_id=session_id,
                    normalized_url=resp.final_url,
                    hostname=resp.hostname,
                    scheme=resp.scheme,
                    port=resp.port,
                    method=method.upper(),
                    status_code=resp.status_code,
                    content_type=resp.content_type,
                    content_length=resp.content_length,
                    content_digest=resp.content_digest,
                    robots_state=robots_state,
                    outcome="success",
                    failure_code=None,
                    created_at=utc_now_iso(),
                )
            )
            for r_hop in resp.redirects:
                self.repo.record_redirect(
                    redirect_id=f"bred_{uuid.uuid4().hex[:12]}",
                    request_id=req_id,
                    hop_index=r_hop.hop_index,
                    from_url=r_hop.from_url,
                    to_url=r_hop.to_url,
                    status_code=r_hop.status_code,
                    allowed=r_hop.allowed,
                    reason=r_hop.reason,
                    created_at=utc_now_iso(),
                )

            sess.request_count += 1
            sess.origin_count = max(sess.origin_count, 1)
            sess.state = "completed"
            sess.updated_at = utc_now_iso()
            sess.completed_at = sess.updated_at
            self.repo.update_session(sess)

            if resp.content_type in {"text/html", "application/xhtml+xml"} and not resp.metadata_only:
                parsed = parse_html_document(resp.body_text)
                readable, confidence = extract_readable_text(parsed)
                links = extract_safe_links(
                    base_url=resp.final_url,
                    base_hostname=resp.hostname,
                    raw_links=parsed.links,
                    allow_http=allow_http,
                )
                return {
                    "request_id": req_id,
                    "final_url": resp.final_url,
                    "hostname": resp.hostname,
                    "status_code": resp.status_code,
                    "content_type": resp.content_type,
                    "content_digest": resp.content_digest,
                    "robots_state": robots_state,
                    "title": parsed.title,
                    "description": parsed.description,
                    "author": parsed.author,
                    "published_at": parsed.published_at,
                    "modified_at": parsed.modified_at,
                    "readable_text": readable,
                    "extraction_confidence": confidence,
                    "links": links,
                }
            return {
                "request_id": req_id,
                "final_url": resp.final_url,
                "hostname": resp.hostname,
                "status_code": resp.status_code,
                "content_type": resp.content_type,
                "content_digest": resp.content_digest,
                "robots_state": robots_state,
                "title": resp.hostname,
                "description": "",
                "author": "unknown",
                "published_at": None,
                "modified_at": None,
                "readable_text": "" if resp.metadata_only else resp.body_text[:100_000],
                "extraction_confidence": "unknown" if resp.metadata_only else "medium",
                "links": [],
            }
        except Exception as exc:
            self.repo.record_request(
                BrowserRequestRecord(
                    request_id=req_id,
                    browser_session_id=session_id,
                    normalized_url=inspection.normalized_url,
                    hostname=inspection.hostname,
                    scheme=inspection.scheme,
                    port=inspection.port,
                    method=method.upper(),
                    status_code=None,
                    content_type=None,
                    content_length=None,
                    content_digest=None,
                    robots_state=robots_state,
                    outcome="blocked",
                    failure_code=type(exc).__name__,
                    created_at=utc_now_iso(),
                )
            )
            sess.state = "failed"
            sess.updated_at = utc_now_iso()
            sess.completed_at = sess.updated_at
            self.repo.update_session(sess)
            raise
        finally:
            self.rate_limiter.release(origin)
