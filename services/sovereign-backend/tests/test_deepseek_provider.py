"""
DeepSeek Provider Integration tests with local deterministic fake HTTP server — Step 42.
Verifies thinking-mode mapping and strict reasoning_content non-persistence/discard.
"""
from __future__ import annotations
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.deepseek import (
    DEEPSEEK_OFFICIAL_ORIGIN,
    DeepSeekProviderAdapter,
    DeepSeekTransport,
)
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
    ProviderStreamEvent,
)
from sovereign_backend.providers.registry import ProviderRegistry, build_default_provider_registry


class _FakeDeepSeekState:
    def __init__(self) -> None:
        self.mode = "ok"
        self.attempts = 0
        self.last_payload: dict[str, Any] = {}


def _start_fake_deepseek_server():
    state = _FakeDeepSeekState()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            pass

        def do_GET(self):
            if self.headers.get("Authorization") != "Bearer sk-ds-valid":
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"authentication_error"}}')
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "data": [{"id": "deepseek-chat"}, {"id": "deepseek-reasoner"}],
            }).encode("utf-8"))

        def do_POST(self):
            if self.headers.get("Authorization") != "Bearer sk-ds-valid":
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"authentication_error"}}')
                return

            length = int(self.headers.get("Content-Length", "0"))
            req_json: dict[str, Any] = json.loads(self.rfile.read(length).decode("utf-8"))
            state.attempts += 1
            state.last_payload = req_json

            if state.mode == "rate_limit_once" and state.attempts == 1:
                self.send_response(429)
                self.send_header("Retry-After", "0.01")
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"rate_limit"}}')
                return

            if req_json.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                frames = [
                    {"choices": [{"delta": {"reasoning_content": "SECRET_COT_DELTA_1"}, "finish_reason": None}]},
                    {"choices": [{"delta": {"content": "Final "}, "finish_reason": None}]},
                    {"choices": [{"delta": {"content": "Answer"}, "finish_reason": "stop"}]},
                    {
                        "choices": [],
                        "usage": {
                            "prompt_tokens": 10,
                            "completion_tokens": 6,
                            "total_tokens": 16,
                            "completion_tokens_details": {"reasoning_tokens": 4},
                        },
                    },
                ]
                for f in frames:
                    self.wfile.write(f"data: {json.dumps(f)}\n\n".encode("utf-8"))
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "role": "assistant",
                            "reasoning_content": "SECRET_COT_NON_STREAM",
                            "content": "Clean Answer",
                        },
                    }
                ],
                "usage": {
                    "prompt_tokens": 8,
                    "completion_tokens": 5,
                    "total_tokens": 13,
                    "completion_tokens_details": {"reasoning_tokens": 3},
                },
            }).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state


def test_deepseek_registered_in_default_registry():
    reg = build_default_provider_registry()
    adapter = reg.get("deepseek")
    assert adapter is not None
    assert adapter.provider_id == "deepseek"
    assert DEEPSEEK_OFFICIAL_ORIGIN in adapter.allowed_origins


@pytest.mark.asyncio
async def test_deepseek_thinking_and_reasoning_privacy(tmp_path):
    server, state = _start_fake_deepseek_server()
    port = server.server_address[1]
    try:
        cfg = DatabaseConfig(data_dir=tmp_path)
        mgr = DatabaseManager(cfg)
        await mgr.initialize()

        transport = DeepSeekTransport(base_origin=f"http://127.0.0.1:{port}", allow_test_loopback=True)
        adapter = DeepSeekProviderAdapter(
            transport=transport,
            default_thinking_mode="enabled",
            default_thinking_effort="maximum",
        )
        reg = ProviderRegistry()
        reg.register(adapter)
        gw = ProviderGatewayService(mgr._config.db_path, registry=reg)

        gw.set_credential("deepseek", "sk-ds-valid")
        assert gw.probe_provider("deepseek").availability_state == "available"
        assert [m.provider_model_id for m in gw.list_models("deepseek")] == ["deepseek-chat", "deepseek-reasoner"]

        gw.set_enabled("deepseek", True)
        state.mode = "rate_limit_once"
        state.attempts = 0
        req = ProviderGenerateRequest(
            provider_id="deepseek",
            model_id="deepseek-reasoner",
            messages=(ProviderMessage(role="user", content="Solve 2+2"),),
            temperature=0.8,
            top_p=0.9,
            explicit_user_confirmed=True,
        )
        resp = gw.generate(req)
        assert resp.text == "Clean Answer"
        assert "SECRET_COT_NON_STREAM" not in resp.text
        assert resp.usage.extra["reasoning_used"] is True
        assert resp.usage.extra["reasoning_tokens"] == 3
        # Sampling params omitted in thinking mode
        assert "temperature" not in state.last_payload
        assert "top_p" not in state.last_payload
        assert state.last_payload["thinking"] == {"type": "enabled"}
        assert state.last_payload["reasoning_effort"] == "max"

        # Streaming separates final answer and discards reasoning_content
        state.mode = "ok"
        events: list[ProviderStreamEvent] = []
        stream_resp = gw.generate_stream(req, events.append)
        assert stream_resp.text == "Final Answer"
        assert stream_resp.usage.extra["reasoning_used"] is True
        assert stream_resp.usage.extra["reasoning_tokens"] == 4
        for ev in events:
            if ev.text_delta:
                assert "SECRET_COT_DELTA_1" not in ev.text_delta

        # Reasoning content & credentials never persisted in SQLite
        raw_db = mgr._config.db_path.read_bytes()
        assert b"SECRET_COT_NON_STREAM" not in raw_db
        assert b"SECRET_COT_DELTA_1" not in raw_db
        assert b"sk-ds-valid" not in raw_db
        gw.shutdown()
    finally:
        server.shutdown()
        server.server_close()
