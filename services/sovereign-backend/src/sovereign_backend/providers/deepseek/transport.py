"""
DeepSeek HTTP transport layer — Step 42.
Fixed official origin, fixed paths (/v1/models, /v1/chat/completions),
Bearer auth only, SSL validation, redirects disabled, no beta endpoints.
"""
from __future__ import annotations
import http.client
import json
import ssl
from typing import Any, Callable, Optional
from urllib.parse import urlparse

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.deepseek.error_mapping import normalize_deepseek_http_error
from sovereign_backend.providers.models import ProviderError
from sovereign_backend.providers.network_policy import validate_provider_url

__all__ = ["DEEPSEEK_OFFICIAL_ORIGIN", "DEEPSEEK_API_VERSION", "DeepSeekTransport"]

DEEPSEEK_OFFICIAL_ORIGIN = "https://api.deepseek.com"
DEEPSEEK_API_VERSION = "v1"
_MAX_CATALOG_BYTES = 2 * 1024 * 1024
_MAX_RESPONSE_BYTES = 1 * 1024 * 1024
_MAX_FRAME_BYTES = 256 * 1024


class DeepSeekTransport:
    def __init__(
        self,
        *,
        base_origin: str = DEEPSEEK_OFFICIAL_ORIGIN,
        allow_test_loopback: bool = False,
        read_timeout: float = 30.0,
    ) -> None:
        self._base_origin = base_origin.rstrip("/")
        self._allow_test_loopback = allow_test_loopback
        self._read_timeout = read_timeout
        self._allowed_origins = (self._base_origin,)

    def _open_connection(self, url: str) -> tuple[http.client.HTTPConnection, str]:
        validate_provider_url(
            url,
            allowed_origins=self._allowed_origins,
            allow_test_loopback=self._allow_test_loopback,
        )
        parsed = urlparse(url)
        path = parsed.path or "/"
        if parsed.scheme == "https":
            conn: http.client.HTTPConnection = http.client.HTTPSConnection(
                parsed.hostname,
                parsed.port or 443,
                timeout=self._read_timeout,
                context=ssl.create_default_context(),
            )
        else:
            conn = http.client.HTTPConnection(
                parsed.hostname,
                parsed.port or 80,
                timeout=self._read_timeout,
            )
        return conn, path

    def get_models(self, credential: str) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}/v1/models"
        conn, req_path = self._open_connection(url)
        try:
            conn.request("GET", req_path, headers={"Authorization": f"Bearer {credential}", "Accept": "application/json"})
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            raw = resp.read(_MAX_CATALOG_BYTES + 1)
            if len(raw) > _MAX_CATALOG_BYTES:
                raise ProviderError("provider-response-too-large", "DeepSeek response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_deepseek_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from DeepSeek.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected DeepSeek JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "DeepSeek request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "DeepSeek network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_chat_completions(self, credential: str, payload: dict[str, Any]) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}/v1/chat/completions"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                req_path,
                body=body,
                headers={"Authorization": f"Bearer {credential}", "Content-Type": "application/json", "Accept": "application/json"},
            )
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            raw = resp.read(_MAX_RESPONSE_BYTES + 1)
            if len(raw) > _MAX_RESPONSE_BYTES:
                raise ProviderError("provider-response-too-large", "DeepSeek response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_deepseek_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from DeepSeek.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected DeepSeek JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "DeepSeek request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "DeepSeek network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_chat_completions_sse(
        self,
        credential: str,
        payload: dict[str, Any],
        cancellation: ProviderCancellationToken,
        on_frame: Callable[[dict[str, Any]], None],
    ) -> Optional[str]:
        url = f"{self._base_origin}/v1/chat/completions"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                req_path,
                body=body,
                headers={"Authorization": f"Bearer {credential}", "Content-Type": "application/json", "Accept": "text/event-stream"},
            )
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            if resp.status >= 400:
                raw = resp.read(65536)
                raise normalize_deepseek_http_error(resp.status, headers, raw)

            while True:
                if cancellation.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "DeepSeek stream cancelled.", retryable=False, provider_request_id=req_id)
                line = resp.readline(_MAX_FRAME_BYTES + 1)
                if not line:
                    break
                if len(line) > _MAX_FRAME_BYTES:
                    raise ProviderError("provider-response-too-large", "DeepSeek stream frame exceeded 256 KiB.", retryable=False, provider_request_id=req_id)
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded or not decoded.startswith("data:"):
                    continue
                data_str = decoded[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    frame = json.loads(data_str)
                except Exception as exc:
                    raise ProviderError("provider-protocol-error", "Malformed SSE JSON frame from DeepSeek.", retryable=False, provider_request_id=req_id) from exc
                if isinstance(frame, dict):
                    on_frame(frame)
            return req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "DeepSeek stream timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "DeepSeek stream connection failed.", retryable=True) from exc
        finally:
            conn.close()
