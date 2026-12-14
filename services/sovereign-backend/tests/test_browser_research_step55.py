"""
Step 55: Browser and Research Tools — unit, SSRF/DNS-rebinding adversarial,
failure-injection, extraction, rate-limit, citation, and comparison tests.
"""
from __future__ import annotations

import asyncio
import socket
import ssl

import pytest

from sovereign_backend.browser_tools import (
    ALLOWED_REQUEST_HEADERS,
    BLOCKED_SCHEMES,
    BrowserSessionService,
    ContentTypePolicyError,
    DnsPolicyError,
    DnsPolicyResolver,
    HostnamePolicyError,
    IpPolicyError,
    NetworkGuard,
    OriginRateLimiter,
    RedirectPolicyError,
    RenderedBrowserAdapter,
    RobotsPolicyService,
    StaticFetchAdapter,
    UrlPolicyError,
    build_safe_request_headers,
    create_strict_ssl_context,
    extract_readable_text,
    extract_safe_links,
    normalize_hostname,
    parse_html_document,
    validate_and_normalize_url,
    validate_public_ip,
    validate_response_content_policy,
)
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.research_tools import ResearchToolsService


@pytest.fixture
def research_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    def fake_dns(host: str, port: int):
        if host == "rebind.example.com":
            return [(socket.AF_INET, "127.0.0.1")]
        if host == "mixed.example.com":
            return [(socket.AF_INET, "93.184.216.34"), (socket.AF_INET, "10.0.0.1")]
        if host == "meta.example.com":
            return [(socket.AF_INET, "169.254.169.254")]
        return [(socket.AF_INET, "93.184.216.34")]

    guard = NetworkGuard(DnsPolicyResolver(resolver=fake_dns))

    def fake_transport(target, method, headers):
        assert "Cookie" not in headers
        assert "Authorization" not in headers
        if target.normalized_url == "https://example.com/redirect-loop":
            return 302, {"location": "https://example.com/redirect-loop"}, b""
        if target.normalized_url == "https://example.com/redirect-local":
            return 302, {"location": "http://127.0.0.1/admin"}, b""
        if target.normalized_url == "https://example.com/download":
            return 200, {"content-type": "application/octet-stream", "content-disposition": "attachment; filename=run.exe"}, b"MZ"
        html = (
            b"<html lang='en'><head><title>Public Research Article</title>"
            b"<meta name='description' content='Safe summary'>"
            b"<meta name='author' content='Dr. Ada'>"
            b"<meta name='article:published_time' content='2026-10-01T00:00:00Z'>"
            b"<script>alert('xss')</script></head>"
            b"<body><h1>Heading One</h1><p>This is a verified public research paragraph with sufficient length for high confidence extraction and citation testing.</p>"
            b"<a href='https://example.com/page2'>Valid Link</a>"
            b"<a href='javascript:alert(1)'>Bad JS</a>"
            b"<a href='http://127.0.0.1/secret'>Bad Local</a></body></html>"
        )
        return 200, {"content-type": "text/html; charset=utf-8", "set-cookie": "sid=secret; HttpOnly"}, html

    adapter = StaticFetchAdapter(guard=guard, transport=fake_transport)
    browser_svc = BrowserSessionService(cfg.db_path, guard=guard, fetch_adapter=adapter)
    research_svc = ResearchToolsService(cfg.db_path)
    return cfg, browser_svc, research_svc


def test_migration_v27_tables_exist(research_env):
    cfg, *_ = research_env
    assert LATEST_VERSION >= 27
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_browser_sessions",
        "sovereign_browser_requests",
        "sovereign_browser_redirects",
        "sovereign_research_source_sets",
        "sovereign_research_sources",
        "sovereign_research_evidence",
        "sovereign_research_citations",
        "sovereign_research_notes",
        "sovereign_research_comparisons",
        "sovereign_browser_policy_versions",
        "sovereign_origin_rate_limits",
    }
    assert expected.issubset(names)


def test_url_normalization_and_scheme_blocking():
    norm, _, host, port, warn = validate_and_normalize_url("HTTPS://Example.COM/a/../b#frag")
    assert norm == "https://example.com/b"
    assert host == "example.com"
    assert port == 443
    assert warn is False

    # HTTP blocked by default, allowed with warning when explicit
    with pytest.raises(UrlPolicyError):
        validate_and_normalize_url("http://example.com/path", allow_http=False)
    norm_http, _, _, port_http, warn_http = validate_and_normalize_url("http://example.com/path", allow_http=True)
    assert norm_http == "http://example.com/path"
    assert port_http == 80
    assert warn_http is True

    # Blocked schemes & credentials & non-default ports
    for bad_scheme in ("file:///etc/passwd", "data:text/html,hi", "javascript:alert(1)", "ftp://example.com/a", "ws://example.com"):
        assert bad_scheme.split(":")[0] in BLOCKED_SCHEMES
        with pytest.raises(UrlPolicyError):
            validate_and_normalize_url(bad_scheme)

    with pytest.raises(UrlPolicyError):
        validate_and_normalize_url("https://user:pass@example.com/")
    with pytest.raises(UrlPolicyError):
        validate_and_normalize_url("https://example.com:8443/")


def test_hostname_and_ip_ssrf_blocking():
    for bad_host in ("localhost", "localhost.localdomain", "printer.local", "internal", "127.0.0.1", "2130706433", "0x7f000001", "*.example.com"):
        with pytest.raises(HostnamePolicyError):
            normalize_hostname(bad_host)

    for bad_ip in ("127.0.0.1", "10.0.0.1", "172.16.0.5", "192.168.1.1", "169.254.169.254", "100.64.0.1", "::1", "fe80::1", "fc00::1", "::ffff:127.0.0.1"):
        with pytest.raises(IpPolicyError):
            validate_public_ip(bad_ip)

    assert str(validate_public_ip("93.184.216.34")) == "93.184.216.34"


def test_dns_rebinding_mixed_answers_and_metadata_blocking(research_env):
    _, browser_svc, _ = research_env
    guard = browser_svc.guard

    with pytest.raises(DnsPolicyError):
        guard.authorize_connection("https://rebind.example.com/")
    with pytest.raises(DnsPolicyError):
        guard.authorize_connection("https://mixed.example.com/")
    with pytest.raises(DnsPolicyError):
        guard.authorize_connection("https://meta.example.com/")


def test_tls_headers_and_content_type_policies():
    ctx = create_strict_ssl_context()
    assert ctx.check_hostname is True
    assert ctx.verify_mode == ssl.CERT_REQUIRED

    headers = build_safe_request_headers()
    assert set(headers.keys()).issubset(ALLOWED_REQUEST_HEADERS)
    assert "Cookie" not in headers
    assert "Authorization" not in headers

    mime, meta_only = validate_response_content_policy(content_type_header="text/html; charset=utf-8", content_disposition_header=None)
    assert mime == "text/html" and meta_only is False

    mime_pdf, meta_pdf = validate_response_content_policy(content_type_header="application/pdf", content_disposition_header=None)
    assert mime_pdf == "application/pdf" and meta_pdf is True

    with pytest.raises(ContentTypePolicyError) as exc_dl:
        validate_response_content_policy(content_type_header="application/octet-stream", content_disposition_header="attachment; filename=x.exe")
    assert exc_dl.value.code == "download-blocked"


def test_fetch_extraction_redirect_and_download_blocking(research_env):
    _, browser_svc, _ = research_env

    # Rendered mode unavailable cleanly
    assert RenderedBrowserAdapter().probe().available is False
    with pytest.raises(RuntimeError):
        browser_svc.create_session(mode="rendered-browser", authorization_grant_id="grant_1")

    sess = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_1")
    out = asyncio.run(browser_svc.fetch_and_extract(session_id=sess.browser_session_id, url="https://example.com/article"))
    assert out["title"] == "Public Research Article"
    assert "alert('xss')" not in out["readable_text"]
    assert "Heading One" in out["readable_text"]
    assert len(out["links"]) == 1
    assert out["links"][0]["normalized_url"] == "https://example.com/page2"

    # Redirect loop blocked
    sess2 = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_2")
    with pytest.raises(RedirectPolicyError):
        asyncio.run(browser_svc.fetch_and_extract(session_id=sess2.browser_session_id, url="https://example.com/redirect-loop"))

    # Redirect to localhost blocked
    sess3 = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_3")
    with pytest.raises(Exception):
        asyncio.run(browser_svc.fetch_and_extract(session_id=sess3.browser_session_id, url="https://example.com/redirect-local"))

    # Download attachment blocked
    sess4 = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_4")
    with pytest.raises(ContentTypePolicyError):
        asyncio.run(browser_svc.fetch_and_extract(session_id=sess4.browser_session_id, url="https://example.com/download"))


def test_robots_rate_limit_and_session_cancellation(research_env):
    _, browser_svc, _ = research_env
    robots = RobotsPolicyService()
    state, delay = robots.evaluate_from_text(
        origin="https://example.com",
        target_url="https://example.com/private-area",
        robots_text="User-agent: *\nDisallow: /private-area\nCrawl-delay: 2\n",
    )
    assert state == "disallowed"
    assert delay == 2.0

    sess = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_5")
    cancelled = browser_svc.cancel_session(sess.browser_session_id)
    assert cancelled.state == "cancelled"
    with pytest.raises(PermissionError):
        asyncio.run(browser_svc.fetch_and_extract(session_id=sess.browser_session_id, url="https://example.com/article"))


def test_research_sources_evidence_citations_and_comparison(research_env):
    _, browser_svc, research_svc = research_env
    ss = research_svc.create_source_set(project_id="proj-1", title="Quantum Study")

    s1 = research_svc.add_source(
        source_set_id=ss.source_set_id,
        normalized_url="https://example.com/a",
        display_url="https://example.com/a",
        hostname="example.com",
        title="Source A",
        author="unknown",
        published_at="2026-11-01T00:00:00Z",
        content_type="text/html",
        content_digest="abc123",
        extraction_confidence="high",
    )
    s2 = research_svc.add_source(
        source_set_id=ss.source_set_id,
        normalized_url="https://other.org/b",
        display_url="https://other.org/b",
        hostname="other.org",
        title="Source B",
        author="Jane Doe",
        published_at=None,
        content_type="text/html",
        content_digest="def456",
        extraction_confidence="medium",
    )

    # Excerpt length limit (> 1000 chars rejected)
    with pytest.raises(ValueError):
        research_svc.add_evidence(source_id=s1.source_id, claim_id="c1", excerpt="x" * 1001, support_type="supports")

    research_svc.add_evidence(source_id=s1.source_id, claim_id="c1", excerpt="Evidence supporting claim c1.", support_type="supports")
    research_svc.add_evidence(source_id=s2.source_id, claim_id="c1", excerpt="Evidence contradicting claim c1.", support_type="contradicts")

    cit = research_svc.create_citation(source_id=s1.source_id, style="markdown")
    assert "unknown" in cit.formatted_text
    assert "https://example.com/a" in cit.formatted_text

    table = research_svc.build_evidence_table(ss.source_set_id)
    assert len(table) == 2

    comp = research_svc.compare_sources(source_set_id=ss.source_set_id, topic="Claim c1")
    assert len(comp["disagreements"]) == 1
    assert len(comp["date_differences"]) == 1

    # Startup recovery marks active sessions as failed
    active_sess = browser_svc.create_session(mode="static-fetch", authorization_grant_id="grant_rec")
    assert active_sess.state == "created"
    recovered = browser_svc.recover_on_startup()
    assert recovered >= 1
