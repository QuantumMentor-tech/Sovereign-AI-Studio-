"""
OpenAI Provider Integration tests with local deterministic fake HTTP server — Step 39.
"""
from __future__ import annotations
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
    ProviderStreamEvent,
)
from sovereign_backend.providers.openai import OpenAIProviderAdapter, OpenAITransport
from sovereign_backend.providers.registry import ProviderRegistry, build_default_provider_registry


class _FakeOpenAIState:
    def __init__(self) -> None:
        self.mode = "ok"
        self.attempts = 0


def _start_fake_openai_server():
    state = _FakeOpenAIState()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            pass

        def do_GET(self):
            auth = self.headers.get("Authorization")
            if auth != "Bearer sk-valid-test":
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.send_header("X-Request-Id", "req-auth-fail")
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"invalid_api_key"}}')
                return

            if state.mode == "redirect":
                self.send_response(302)
                self.send_header("Location", "https://evil.example.com")
                self.end_headers()
                return

            if state.mode == "malformed":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b"{not-valid-json")
                return

            if state.mode == "unavailable":
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b'{"error":{"type":"server_error"}}')
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("X-Request-Id", "req-models-1")
            self.end_headers()
            body = json.dumps({
                "object": "list",
                "data": [
                    {"id": "gpt-test-mini", "object": "model"},
                    {"id": "gpt-test-pro", "object": "model"},
                ],
            }).encode("utf-8")
            self.wfile.write(body)

        def do_POST(self):
            auth = self.headers.get("Authorization")
            if auth != "Bearer sk-valid-test":
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"invalid_api_key"}}')
                return

            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            req_json: dict[str, Any] = json.loads(raw_body.decode("utf-8"))
            state.attempts += 1

            if state.mode == "rate_limit_once" and state.attempts == 1:
                self.send_response(429)
                self.send_header("Retry-After", "0.01")
                self.send_header("X-Request-Id", "req-rl-1")
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"rate_limit_exceeded"}}')
                return

            if state.mode == "content_filter":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("X-Request-Id", "req-cf-1")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "choices": [{"finish_reason": "content_filter", "message": {"role": "assistant", "content": ""}}]
                }).encode("utf-8"))
                return

            if req_json.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("X-Request-Id", "req-stream-1")
                self.end_headers()
                frames = [
                    {"choices": [{"delta": {"content": "Hello "}, "finish_reason": None}]},
                    {"choices": [{"delta": {"content": "world"}, "finish_reason": "stop"}]},
                    {"choices": [], "usage": {"prompt_tokens": 8, "completion_tokens": 2, "total_tokens": 10}},
                ]
                for f in frames:
                    self.wfile.write(f"data: {json.dumps(f)}\n\n".encode("utf-8"))
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("X-Request-Id", "req-gen-1")
            self.end_headers()
            self.wfile.write(json.dumps({
                "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "Pong"}}],
                "usage": {"prompt_tokens": 6, "completion_tokens": 1, "total_tokens": 7},
            }).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state


def test_openai_registered_in_default_registry():
    reg = build_default_provider_registry()
    adapter = reg.get("openai")
    assert adapter is not None
    assert adapter.provider_id == "openai"
    assert adapter.display_name == "OpenAI"
    assert "https://api.openai.com" in adapter.allowed_origins


@pytest.mark.asyncio
async def test_openai_fake_server_full_lifecycle(tmp_path):
    server, state = _start_fake_openai_server()
    port = server.server_address[1]
    try:
        cfg = DatabaseConfig(data_dir=tmp_path)
        mgr = DatabaseManager(cfg)
        await mgr.initialize()

        transport = OpenAITransport(base_origin=f"http://127.0.0.1:{port}", allow_test_loopback=True)
        adapter = OpenAIProviderAdapter(transport=transport)
        reg = ProviderRegistry()
        reg.register(adapter)
        gw = ProviderGatewayService(mgr._config.db_path, registry=reg)

        # Auth failure probe
        gw.set_credential("openai", "sk-wrong")
        probe_fail = gw.probe_provider("openai")
        assert probe_fail.availability_state == "unavailable"
        assert probe_fail.error_category == "provider-authentication-failed"

        # Valid auth probe (still disabled until explicit enable)
        gw.set_credential("openai", "sk-valid-test")
        probe_ok = gw.probe_provider("openai")
        assert probe_ok.availability_state == "available"
        assert gw.get_provider("openai").enabled is False

        # Model discovery + cache + stale fallback
        models = gw.list_models("openai")
        assert [m.provider_model_id for m in models] == ["gpt-test-mini", "gpt-test-pro"]

        state.mode = "unavailable"
        stale = gw.list_models("openai", force_refresh=True)
        assert stale[0].status == "stale"

        state.mode = "redirect"
        with pytest.raises(ProviderError):
            adapter._transport.get_json("/v1/models", "sk-valid-test")

        state.mode = "malformed"
        with pytest.raises(ProviderError) as mal_err:
            adapter._transport.get_json("/v1/models", "sk-valid-test")
        assert mal_err.value.category == "provider-protocol-error"

        # Non-streaming + rate limit retry
        gw.set_enabled("openai", True)
        state.mode = "rate_limit_once"
        state.attempts = 0
        req = ProviderGenerateRequest(
            provider_id="openai",
            model_id="gpt-test-mini",
            messages=(ProviderMessage(role="user", content="Ping"),),
            system_instruction="Be concise.",
            explicit_user_confirmed=True,
        )
        resp = gw.generate(req)
        assert resp.text == "Pong"
        assert resp.usage.total_tokens == 7
        assert state.attempts == 2

        # Content filter
        state.mode = "content_filter"
        with pytest.raises(ProviderError) as cf_err:
            gw.generate(req)
        assert cf_err.value.category == "provider-content-blocked"

        # Streaming
        state.mode = "ok"
        events: list[ProviderStreamEvent] = []
        stream_resp = gw.generate_stream(req, events.append)
        assert stream_resp.text == "Hello world"
        assert stream_resp.usage.total_tokens == 10
        assert any(e.event_type == "delta" and e.text_delta == "Hello " for e in events)
        assert events[-1].event_type == "completed"

        # Secret & prompt non-persistence check
        raw_db = mgr._config.db_path.read_bytes()
        assert b"sk-valid-test" not in raw_db
        assert b"Ping" not in raw_db
        assert b"Hello world" not in raw_db
        gw.shutdown()
    finally:
        server.shutdown()
        server.server_close()
