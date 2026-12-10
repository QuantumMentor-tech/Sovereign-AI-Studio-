"""
Anthropic Provider Integration tests with local deterministic fake HTTP server — Step 40.
"""
from __future__ import annotations
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.anthropic import (
    ANTHROPIC_API_VERSION,
    AnthropicProviderAdapter,
    AnthropicTransport,
)
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
    ProviderStreamEvent,
)
from sovereign_backend.providers.registry import ProviderRegistry, build_default_provider_registry


class _FakeAnthropicState:
    def __init__(self) -> None:
        self.mode = "ok"
        self.attempts = 0
        self.last_system: str | None = None


def _start_fake_anthropic_server():
    state = _FakeAnthropicState()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            pass

        def do_GET(self):
            key = self.headers.get("x-api-key")
            ver = self.headers.get("anthropic-version")
            if key != "sk-ant-valid-test" or ver != ANTHROPIC_API_VERSION:
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.send_header("request-id", "req_ant_auth_fail")
                self.end_headers()
                self.wfile.write(b'{"error":{"type":"authentication_error"}}')
                return

            if state.mode == "unavailable":
                self.send_response(529)
                self.end_headers()
                self.wfile.write(b'{"error":{"type":"overloaded_error"}}')
                return

            if state.mode == "redirect":
                self.send_response(302)
                self.send_header("Location", "https://evil.example.com")
                self.end_headers()
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("request-id", "req_ant_models")
            self.end_headers()
            self.wfile.write(json.dumps({
                "data": [
                    {"id": "claude-test-haiku", "display_name": "Claude Test Haiku"},
                    {"id": "claude-test-sonnet", "display_name": "Claude Test Sonnet"},
                ],
            }).encode("utf-8"))

        def do_POST(self):
            key = self.headers.get("x-api-key")
            ver = self.headers.get("anthropic-version")
            if key != "sk-ant-valid-test" or ver != ANTHROPIC_API_VERSION:
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b'{"error":{"type":"authentication_error"}}')
                return

            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            req_json: dict[str, Any] = json.loads(raw_body.decode("utf-8"))
            state.attempts += 1
            state.last_system = req_json.get("system")

            if state.mode == "rate_limit_once" and state.attempts == 1:
                self.send_response(429)
                self.send_header("Retry-After", "0.01")
                self.send_header("request-id", "req_ant_rl")
                self.end_headers()
                self.wfile.write(b'{"error":{"type":"rate_limit_error"}}')
                return

            if state.mode == "refusal":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("request-id", "req_ant_refusal")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "stop_reason": "refusal",
                    "content": [],
                }).encode("utf-8"))
                return

            if req_json.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("request-id", "req_ant_stream")
                self.end_headers()
                sse_lines = [
                    'event: message_start\ndata: {"type":"message_start","message":{"usage":{"input_tokens":11,"cache_read_input_tokens":3}}}\n\n',
                    'event: content_block_delta\ndata: {"type":"content_block_delta","delta":{"type":"thinking_delta","thinking":"hidden thought"}}\n\n',
                    'event: content_block_delta\ndata: {"type":"content_block_delta","delta":{"type":"text_delta","text":"Hi "}}\n\n',
                    'event: content_block_delta\ndata: {"type":"content_block_delta","delta":{"type":"text_delta","text":"Claude"}}\n\n',
                    'event: message_delta\ndata: {"type":"message_delta","delta":{"stop_reason":"end_turn"},"usage":{"output_tokens":4}}\n\n',
                    'event: message_stop\ndata: {"type":"message_stop"}\n\n',
                ]
                for ln in sse_lines:
                    self.wfile.write(ln.encode("utf-8"))
                self.wfile.flush()
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("request-id", "req_ant_msg")
            self.end_headers()
            self.wfile.write(json.dumps({
                "stop_reason": "end_turn",
                "content": [
                    {"type": "thinking", "thinking": "secret chain of thought"},
                    {"type": "text", "text": "Anthropic Pong"},
                ],
                "usage": {"input_tokens": 9, "output_tokens": 2, "cache_read_input_tokens": 4},
            }).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state


def test_anthropic_registered_in_default_registry():
    reg = build_default_provider_registry()
    adapter = reg.get("anthropic")
    assert adapter is not None
    assert adapter.provider_id == "anthropic"
    assert adapter.display_name == "Anthropic"
    assert "https://api.anthropic.com" in adapter.allowed_origins
    assert reg.get("openai") is not None


@pytest.mark.asyncio
async def test_anthropic_fake_server_full_lifecycle(tmp_path):
    server, state = _start_fake_anthropic_server()
    port = server.server_address[1]
    try:
        cfg = DatabaseConfig(data_dir=tmp_path)
        mgr = DatabaseManager(cfg)
        await mgr.initialize()

        transport = AnthropicTransport(base_origin=f"http://127.0.0.1:{port}", allow_test_loopback=True)
        adapter = AnthropicProviderAdapter(transport=transport)
        reg = ProviderRegistry()
        reg.register(adapter)
        gw = ProviderGatewayService(mgr._config.db_path, registry=reg)

        # Auth failure
        gw.set_credential("anthropic", "sk-ant-wrong")
        probe_fail = gw.probe_provider("anthropic")
        assert probe_fail.availability_state == "unavailable"
        assert probe_fail.error_category == "provider-authentication-failed"

        # Valid auth
        gw.set_credential("anthropic", "sk-ant-valid-test")
        probe_ok = gw.probe_provider("anthropic")
        assert probe_ok.availability_state == "available"
        assert gw.get_provider("anthropic").enabled is False

        # Dynamic model catalog + stale fallback
        models = gw.list_models("anthropic")
        assert [m.provider_model_id for m in models] == ["claude-test-haiku", "claude-test-sonnet"]

        state.mode = "unavailable"
        stale = gw.list_models("anthropic", force_refresh=True)
        assert stale[0].status == "stale"

        state.mode = "redirect"
        with pytest.raises(ProviderError):
            adapter._transport.get_json("/v1/models", "sk-ant-valid-test")

        # Non-streaming + system mapping + rate limit retry + hidden thinking exclusion
        gw.set_enabled("anthropic", True)
        state.mode = "rate_limit_once"
        state.attempts = 0
        req = ProviderGenerateRequest(
            provider_id="anthropic",
            model_id="claude-test-haiku",
            messages=(ProviderMessage(role="user", content="Anthropic Ping"),),
            system_instruction="Follow safety rules.",
            explicit_user_confirmed=True,
        )
        resp = gw.generate(req)
        assert resp.text == "Anthropic Pong"
        assert "secret chain of thought" not in resp.text
        assert state.last_system == "Follow safety rules."
        assert resp.usage.input_tokens == 9
        assert resp.usage.output_tokens == 2
        assert resp.usage.cached_input_tokens == 4
        assert resp.usage.total_tokens == 11
        assert state.attempts == 2

        # Refusal
        state.mode = "refusal"
        with pytest.raises(ProviderError) as ref_err:
            gw.generate(req)
        assert ref_err.value.category == "provider-content-blocked"

        # Streaming + thinking_delta excluded
        state.mode = "ok"
        events: list[ProviderStreamEvent] = []
        stream_resp = gw.generate_stream(req, events.append)
        assert stream_resp.text == "Hi Claude"
        assert "hidden thought" not in stream_resp.text
        assert stream_resp.usage.input_tokens == 11
        assert stream_resp.usage.output_tokens == 4
        assert stream_resp.usage.total_tokens == 15
        assert events[-1].event_type == "completed"

        # Secret & prompt non-persistence check
        raw_db = mgr._config.db_path.read_bytes()
        assert b"sk-ant-valid-test" not in raw_db
        assert b"Anthropic Ping" not in raw_db
        assert b"Anthropic Pong" not in raw_db
        gw.shutdown()
    finally:
        server.shutdown()
        server.server_close()
