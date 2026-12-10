"""
Compatible OpenAI-format provider SSRF, DNS-rebinding, redirect, allowlist,
and archive/restore tests — Step 42.
"""
from __future__ import annotations
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.compatible.dns_policy import resolve_and_validate_host, validate_resolved_ip
from sovereign_backend.providers.compatible.network_guard import CompatibleNetworkGuard
from sovereign_backend.providers.compatible.service import CompatibleProviderService
from sovereign_backend.providers.compatible.transport import CompatibleTransport
from sovereign_backend.providers.compatible.url_policy import validate_compatible_base_url
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
)


def test_ssrf_url_and_dns_policies():
    # Valid HTTPS
    norm, host = validate_compatible_base_url("https://api.example.com/")
    assert norm == "https://api.example.com"
    assert host == "api.example.com"

    # Reject HTTP, userinfo, query, fragment, path, localhost, numeric IPs
    for bad in (
        "http://api.example.com",
        "https://user:pass@api.example.com",
        "https://api.example.com?token=1",
        "https://api.example.com#frag",
        "https://api.example.com/v1/chat",
        "https://localhost",
        "https://myhost.local",
        "https://127.0.0.1",
        "https://169.254.169.254",
        "https://*.example.com",
    ):
        with pytest.raises(ProviderError):
            validate_compatible_base_url(bad)

    # Blocked IP ranges (loopback, private IPv4/IPv6, link-local, metadata, benchmark, docs)
    for bad_ip in (
        "127.0.0.1",
        "10.0.0.1",
        "172.16.5.10",
        "192.168.1.1",
        "169.254.169.254",
        "100.64.0.1",
        "198.18.0.1",
        "192.0.2.1",
        "::1",
        "fe80::1",
        "fc00::1",
        "2001:db8::1",
        "fd00:ec2::254",
        "::ffff:127.0.0.1",
    ):
        with pytest.raises(ProviderError):
            validate_resolved_ip(bad_ip)

    # DNS rebinding simulation: first public IP, then rebinds to loopback
    dns_answers = [
        [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))],
        [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))],
    ]
    call_idx = {"i": 0}

    def _fake_resolver(_host, _port, type=None):  # noqa: A002
        res = dns_answers[min(call_idx["i"], len(dns_answers) - 1)]
        call_idx["i"] += 1
        return res

    guard = CompatibleNetworkGuard(resolver=_fake_resolver)
    guard.validate_before_connect("https://rebind.example.com")
    guard.invalidate_cache()
    with pytest.raises(ProviderError):
        guard.validate_before_connect("https://rebind.example.com")


def _start_fake_compatible_server():
    state = {"mode": "ok"}

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            pass

        def do_GET(self):
            if self.headers.get("Authorization") != "Bearer compat-secret":
                self.send_response(401)
                self.end_headers()
                return
            if state["mode"] == "redirect":
                self.send_response(302)
                self.send_header("Location", "https://evil.example.com")
                self.end_headers()
                return
            if state["mode"] == "html":
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<!DOCTYPE html><html><body>Login</body></html>")
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"data": [{"id": "compat-model-1"}]}).encode("utf-8"))

        def do_POST(self):
            if self.headers.get("Authorization") != "Bearer compat-secret":
                self.send_response(401)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length", "0"))
            req_json: dict[str, Any] = json.loads(self.rfile.read(length).decode("utf-8"))
            if req_json.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b'data: {"choices":[{"delta":{"content":"Streamed "}}]}\n\n')
                self.wfile.write(b'data: {"choices":[{"delta":{"content":"Compat"},"finish_reason":"stop"}]}\n\n')
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "Compat OK"}}],
            }).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state


@pytest.mark.asyncio
async def test_compatible_provider_lifecycle_allowlist_archive_and_manifest(tmp_path):
    server, state = _start_fake_compatible_server()
    port = server.server_address[1]
    try:
        cfg = DatabaseConfig(data_dir=tmp_path)
        mgr = DatabaseManager(cfg)
        await mgr.initialize()

        guard = CompatibleNetworkGuard(allow_test_loopback=True)
        transport = CompatibleTransport(network_guard=guard)
        svc = CompatibleProviderService(
            mgr._config.db_path,
            transport=transport,
            allow_test_loopback=True,
        )

        rec = svc.create_provider(display_name="My Compat", base_url=f"http://127.0.0.1:{port}")
        cid = rec.compatible_provider_id
        svc.set_credential(cid, "compat-secret")

        # Redirect rejected
        state["mode"] = "redirect"
        with pytest.raises(ProviderError) as redir_err:
            svc.test_connection(cid)
        assert "provider-redirect-rejected" in redir_err.value.safe_message

        # HTML rejected
        state["mode"] = "html"
        with pytest.raises(ProviderError) as html_err:
            svc.test_connection(cid)
        assert html_err.value.category == "provider-protocol-error"

        # Normal test & model discovery
        state["mode"] = "ok"
        tested = svc.test_connection(cid)
        assert tested.availability_state == "available"
        models = svc.refresh_models(cid)
        assert [m.provider_model_id for m in models] == ["compat-model-1"]

        svc.update_provider(cid, enabled=True)
        req = ProviderGenerateRequest(
            provider_id=cid,
            model_id="compat-model-1",
            messages=(ProviderMessage(role="user", content="Hello"),),
            explicit_user_confirmed=True,
        )
        # Empty allowlist rejects generation
        with pytest.raises(ProviderError) as al_err:
            svc.generate(cid, req)
        assert al_err.value.category == "provider-model-not-found"

        # Enable model in allowlist -> succeeds (missing usage handled safely)
        svc.set_model_allowlist(cid, ["compat-model-1"])
        resp = svc.generate(cid, req)
        assert resp.text == "Compat OK"
        assert resp.usage.provider_reported is False

        # Archive disables calls, restore re-enables record
        archived = svc.archive_provider(cid)
        assert archived is not None and archived.status == "archived" and archived.enabled is False
        with pytest.raises(ProviderError):
            svc.generate(cid, req)
        restored = svc.restore_provider(cid)
        assert restored is not None and restored.status == "active"

        # Credential never persisted in SQLite
        assert b"compat-secret" not in mgr._config.db_path.read_bytes()
    finally:
        server.shutdown()
        server.server_close()

    repo_root = Path(__file__).resolve().parents[3]
    manifest = json.loads(
        (repo_root / "docs/sovereign/engineering/providers/DEEPSEEK_COMPATIBLE_PROVIDER_MANIFEST.json").read_text(encoding="utf-8")
    )
    assert manifest["deepseek_provider_created"] is True
    assert manifest["compatible_provider_created"] is True
    assert manifest["reasoning_content_displayed"] is False
    assert manifest["reasoning_content_persisted"] is False
    assert manifest["compatible_https_required"] is True
    assert manifest["redirects_allowed"] is False
    assert manifest["forge_mind_integrated"] is False
