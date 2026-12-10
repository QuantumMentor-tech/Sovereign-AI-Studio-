"""
Google Gemini Provider Integration tests with local deterministic fake HTTP server — Step 41.
"""
from __future__ import annotations
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.gemini import (
    GEMINI_API_VERSION,
    GEMINI_OFFICIAL_ORIGIN,
    GEMINI_PROVIDER_ID,
    GeminiTransport,
    GoogleGeminiProviderAdapter,
)
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
    ProviderStreamEvent,
)
from sovereign_backend.providers.registry import ProviderRegistry, build_default_provider_registry


class _FakeGeminiState:
    def __init__(self) -> None:
        self.mode = "ok"
        self.attempts = 0
        self.last_system: dict[str, Any] | None = None
        self.last_contents: list[dict[str, Any]] | None = None
        self.last_path: str = ""


def _start_fake_gemini_server():
    state = _FakeGeminiState()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            pass

        def do_GET(self):
            state.last_path = self.path
            # Must use x-goog-api-key header, never query-string key
            assert "key=" not in self.path
            key = self.headers.get("x-goog-api-key")
            if key != "AIza-valid-test-key":
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.send_header("x-request-id", "gem-auth-fail")
                self.end_headers()
                self.wfile.write(b'{"error":{"status":"UNAUTHENTICATED"}}')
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
                self.wfile.write(b"{bad-json")
                return

            if state.mode == "unavailable":
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b'{"error":{"status":"UNAVAILABLE"}}')
                return

            if state.mode == "oversized":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b"x" * (2 * 1024 * 1024 + 64))
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("x-request-id", "gem-models-1")
            self.end_headers()
            if "pageToken=page2" in self.path:
                payload = {
                    "models": [
                        {
                            "name": "models/gemini-test-pro",
                            "displayName": "Gemini Test Pro",
                            "inputTokenLimit": 1000000,
                            "outputTokenLimit": 8192,
                            "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                        }
                    ]
                }
            else:
                payload = {
                    "models": [
                        {
                            "name": "models/gemini-test-flash",
                            "displayName": "Gemini Test Flash",
                            "inputTokenLimit": 1000000,
                            "outputTokenLimit": 8192,
                            "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                        }
                    ],
                    "nextPageToken": "page2",
                }
            self.wfile.write(json.dumps(payload).encode("utf-8"))

        def do_POST(self):
            state.last_path = self.path
            assert "key=" not in self.path
            key = self.headers.get("x-goog-api-key")
            if key != "AIza-valid-test-key":
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b'{"error":{"status":"UNAUTHENTICATED"}}')
                return

            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            req_json: dict[str, Any] = json.loads(raw_body.decode("utf-8"))
            state.attempts += 1
            state.last_system = req_json.get("systemInstruction")
            state.last_contents = req_json.get("contents")

            if state.mode == "rate_limit_once" and state.attempts == 1:
                self.send_response(429)
                self.send_header("Retry-After", "0.01")
                self.send_header("x-request-id", "gem-rl-1")
                self.end_headers()
                self.wfile.write(b'{"error":{"status":"RESOURCE_EXHAUSTED"}}')
                return

            if state.mode == "prompt_blocked":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("x-request-id", "gem-block-1")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "promptFeedback": {"blockReason": "SAFETY"},
                }).encode("utf-8"))
                return

            if state.mode == "candidate_safety":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}],
                }).encode("utf-8"))
                return

            if ":streamGenerateContent" in self.path:
                assert "alt=sse" in self.path
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("x-request-id", "gem-stream-1")
                self.end_headers()
                chunks = [
                    {"candidates": [{"content": {"parts": [{"text": "Hello "}]}}]},
                    {
                        "candidates": [{"content": {"parts": [{"text": "Gemini"}]}, "finishReason": "STOP"}],
                        "usageMetadata": {
                            "promptTokenCount": 7,
                            "candidatesTokenCount": 2,
                            "cachedContentTokenCount": 1,
                            "totalTokenCount": 9,
                        },
                    },
                ]
                for ch in chunks:
                    self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    if state.mode == "slow_stream":
                        time.sleep(0.05)
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("x-request-id", "gem-gen-1")
            self.end_headers()
            text_out = '{"status":"ok"}' if req_json.get("generationConfig", {}).get("responseMimeType") == "application/json" else "Gemini Pong"
            self.wfile.write(json.dumps({
                "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": text_out}]}}],
                "usageMetadata": {
                    "promptTokenCount": 6,
                    "candidatesTokenCount": 2,
                    "cachedContentTokenCount": 0,
                    "totalTokenCount": 8,
                },
            }).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state


def test_gemini_registered_in_default_registry_and_rejects_duplicate():
    reg = build_default_provider_registry()
    adapter = reg.get(GEMINI_PROVIDER_ID)
    assert adapter is not None
    assert adapter.provider_id == "google-gemini"
    assert adapter.display_name == "Google Gemini"
    assert adapter.api_surface_version == GEMINI_API_VERSION
    assert GEMINI_OFFICIAL_ORIGIN in adapter.allowed_origins
    with pytest.raises(ValueError):
        reg.register(adapter)


@pytest.mark.asyncio
async def test_gemini_fake_server_full_lifecycle(tmp_path):
    server, state = _start_fake_gemini_server()
    port = server.server_address[1]
    try:
        cfg = DatabaseConfig(data_dir=tmp_path)
        mgr = DatabaseManager(cfg)
        await mgr.initialize()

        transport = GeminiTransport(base_origin=f"http://127.0.0.1:{port}", allow_test_loopback=True)
        adapter = GoogleGeminiProviderAdapter(transport=transport)
        reg = ProviderRegistry()
        reg.register(adapter)
        gw = ProviderGatewayService(mgr._config.db_path, registry=reg)

        # Auth failure probe
        gw.set_credential("google-gemini", "AIza-wrong")
        probe_fail = gw.probe_provider("google-gemini")
        assert probe_fail.availability_state == "unavailable"
        assert probe_fail.error_category == "provider-authentication-failed"

        # Valid auth probe (remains disabled until explicitly enabled)
        gw.set_credential("google-gemini", "AIza-valid-test-key")
        probe_ok = gw.probe_provider("google-gemini")
        assert probe_ok.availability_state == "available"
        assert gw.get_provider("google-gemini").enabled is False

        # Dynamic model discovery with pagination + cache + stale fallback
        models = gw.list_models("google-gemini")
        assert [m.provider_model_id for m in models] == ["gemini-test-flash", "gemini-test-pro"]
        assert models[0].input_token_limit == 1000000

        state.mode = "unavailable"
        stale = gw.list_models("google-gemini", force_refresh=True)
        assert stale[0].status == "stale"

        state.mode = "redirect"
        with pytest.raises(ProviderError):
            transport.list_models_page("AIza-valid-test-key")

        state.mode = "malformed"
        with pytest.raises(ProviderError) as mal_err:
            transport.list_models_page("AIza-valid-test-key")
        assert mal_err.value.category == "provider-protocol-error"

        state.mode = "oversized"
        with pytest.raises(ProviderError) as over_err:
            transport.list_models_page("AIza-valid-test-key")
        assert over_err.value.category == "provider-response-too-large"

        # Non-streaming + system instruction + multi-turn role mapping + rate limit retry
        gw.set_enabled("google-gemini", True)
        state.mode = "rate_limit_once"
        state.attempts = 0
        req = ProviderGenerateRequest(
            provider_id="google-gemini",
            model_id="gemini-test-flash",
            messages=(
                ProviderMessage(role="user", content="Hi"),
                ProviderMessage(role="assistant", content="Hello"),
                ProviderMessage(role="user", content="Gemini Ping"),
            ),
            system_instruction="Be concise.",
            explicit_user_confirmed=True,
        )
        resp = gw.generate(req)
        assert resp.text == "Gemini Pong"
        assert state.last_system == {"parts": [{"text": "Be concise."}]}
        assert [c["role"] for c in state.last_contents] == ["user", "model", "user"]
        assert resp.usage.total_tokens == 8
        assert state.attempts == 2

        # JSON response format
        state.mode = "ok"
        json_req = ProviderGenerateRequest(
            provider_id="google-gemini",
            model_id="gemini-test-flash",
            messages=(ProviderMessage(role="user", content="Return JSON"),),
            response_format="json-object",
            explicit_user_confirmed=True,
        )
        json_resp = gw.generate(json_req)
        assert json.loads(json_resp.text) == {"status": "ok"}

        # Content block outcomes
        state.mode = "prompt_blocked"
        with pytest.raises(ProviderError) as pb_err:
            gw.generate(req)
        assert pb_err.value.category == "provider-content-blocked"

        state.mode = "candidate_safety"
        with pytest.raises(ProviderError) as cs_err:
            gw.generate(req)
        assert cs_err.value.category == "provider-content-blocked"

        # Streaming SSE
        state.mode = "ok"
        events: list[ProviderStreamEvent] = []
        stream_resp = gw.generate_stream(req, events.append)
        assert stream_resp.text == "Hello Gemini"
        assert stream_resp.usage.input_tokens == 7
        assert stream_resp.usage.output_tokens == 2
        assert stream_resp.usage.cached_input_tokens == 1
        assert stream_resp.usage.total_tokens == 9
        assert [e.sequence for e in events] == list(range(1, len(events) + 1))
        assert events[-1].event_type == "completed"

        # Stream cancellation
        state.mode = "slow_stream"
        cancel_tok = ProviderCancellationToken()
        cancel_tok.cancel()
        with pytest.raises(ProviderError) as cancel_err:
            adapter.generate_stream(req, "AIza-valid-test-key", cancel_tok, lambda _e: None)
        assert cancel_err.value.category == "provider-stream-interrupted"

        # Secret, prompt, and output non-persistence check
        raw_db = mgr._config.db_path.read_bytes()
        assert b"AIza-valid-test-key" not in raw_db
        assert b"Gemini Ping" not in raw_db
        assert b"Gemini Pong" not in raw_db
        assert b"Hello Gemini" not in raw_db
        gw.shutdown()
    finally:
        server.shutdown()
        server.server_close()


def test_step_41_manifest():
    repo_root = Path(__file__).resolve().parents[3]
    manifest_path = repo_root / "docs/sovereign/engineering/providers/gemini/GEMINI_PROVIDER_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["provider_id"] == "google-gemini"
    assert manifest["provider_registered"] is True
    assert manifest["official_docs_reviewed"] is True
    assert manifest["dynamic_model_catalog"] is True
    assert manifest["plaintext_credential_persistence"] is False
    assert manifest["renderer_receives_credentials"] is False
    assert manifest["forge_mind_integrated"] is False
