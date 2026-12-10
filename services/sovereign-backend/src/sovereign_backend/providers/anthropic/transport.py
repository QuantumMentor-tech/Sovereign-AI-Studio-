"""
Anthropic HTTP transport layer — Step 40.
Isolates endpoint paths, x-api-key and anthropic-version headers, SSL validation,
redirects disabled, bounded frame/body sizes, and error normalization.
Never logs credentials, prompts, or response bodies.
"""
from __future__ import annotations
import http.client
import json
import ssl
from typing import Any, Callable, Optional
from urllib.parse import urlparse

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.models import ProviderError
from sovereign_backend.providers.network_policy import validate_provider_url

__all__ = [
    "ANTHROPIC_OFFICIAL_ORIGIN",
    "ANTHROPIC_API_VERSION",
    "MAX_CATALOG_BYTES",
    "MAX_RESPONSE_BYTES",
    "MAX_STREAM_FRAME_BYTES",
    "AnthropicTransport",
]

ANTHROPIC_OFFICIAL_ORIGIN = "https://api.anthropic.com"
ANTHROPIC_API_VERSION = "2023-06-01"
MAX_CATALOG_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_RESPONSE_BYTES = 1 * 1024 * 1024  # 1 MiB
MAX_STREAM_FRAME_BYTES = 256 * 1024  # 256 KiB


class AnthropicTransport:
    def __init__(
        self,
        *,
        base_origin: str = ANTHROPIC_OFFICIAL_ORIGIN,
        api_version: str = ANTHROPIC_API_VERSION,
        allow_test_loopback: bool = False,
        connect_timeout: float = 10.0,
        read_timeout: float = 30.0,
    ) -> None:
        self._base_origin = base_origin.rstrip("/")
        self._api_version = api_version
        self._allow_test_loopback = allow_test_loopback
        self._connect_timeout = connect_timeout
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
        if parsed.query:
            path = f"{path}?{parsed.query}"
        if parsed.scheme == "https":
            ctx = ssl.create_default_context()
            conn: http.client.HTTPConnection = http.client.HTTPSConnection(
                parsed.hostname,
                parsed.port or 443,
                timeout=self._read_timeout,
                context=ctx,
            )
        else:
            conn = http.client.HTTPConnection(
                parsed.hostname,
                parsed.port or 80,
                timeout=self._read_timeout,
            )
        return conn, path

    @staticmethod
    def normalize_http_error(
        status: int,
        headers: dict[str, str],
        body_bytes: bytes,
    ) -> ProviderError:
        req_id = headers.get("request-id") or headers.get("x-request-id")
        retry_after: Optional[float] = None
        ra_raw = headers.get("retry-after")
        if ra_raw:
            try:
                retry_after = float(ra_raw)
            except ValueError:
                retry_after = None

        err_type = ""
        try:
            parsed = json.loads(body_bytes.decode("utf-8", errors="replace"))
            if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
                err_type = str(parsed["error"].get("type") or "")
        except Exception:
            pass

        if status == 401:
            return ProviderError("provider-authentication-failed", "Anthropic authentication failed.", retryable=False, provider_request_id=req_id)
        if status == 403:
            return ProviderError("provider-permission-denied", "Anthropic permission denied.", retryable=False, provider_request_id=req_id)
        if status == 404:
            return ProviderError("provider-model-not-found", "Requested Anthropic model was not found.", retryable=False, provider_request_id=req_id)
        if status == 429:
            return ProviderError("provider-rate-limited", "Anthropic rate limit reached.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
        if status == 529:
            return ProviderError("provider-unavailable", "Anthropic service is temporarily overloaded.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
        if status == 400 or status == 422:
            if "credit" in err_type or "billing" in err_type:
                return ProviderError("provider-quota-exhausted", "Anthropic quota or credit exhausted.", retryable=False, provider_request_id=req_id)
            return ProviderError("provider-invalid-request", "Anthropic rejected the request parameters.", retryable=False, provider_request_id=req_id)
        if status >= 500:
            return ProviderError("provider-unavailable", "Anthropic service is temporarily unavailable.", retryable=True, provider_request_id=req_id)
        return ProviderError("provider-protocol-error", f"Unexpected Anthropic HTTP status {status}.", retryable=False, provider_request_id=req_id)

    def _auth_headers(self, credential: str, accept: str = "application/json") -> dict[str, str]:
        return {
            "x-api-key": credential,
            "anthropic-version": self._api_version,
            "Accept": accept,
        }

    def get_json(self, path: str, credential: str, *, max_bytes: int = MAX_CATALOG_BYTES) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        try:
            conn.request("GET", req_path, headers=self._auth_headers(credential))
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("request-id") or headers.get("x-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Provider response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise self.normalize_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from Anthropic.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected Anthropic JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Anthropic request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Anthropic network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_json(self, path: str, credential: str, payload: dict[str, Any], *, max_bytes: int = MAX_RESPONSE_BYTES) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        headers = self._auth_headers(credential)
        headers["Content-Type"] = "application/json"
        try:
            conn.request("POST", req_path, body=body, headers=headers)
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = resp_headers.get("request-id") or resp_headers.get("x-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Provider response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise self.normalize_http_error(resp.status, resp_headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from Anthropic.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected Anthropic JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Anthropic request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Anthropic network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_sse(
        self,
        path: str,
        credential: str,
        payload: dict[str, Any],
        cancellation: ProviderCancellationToken,
        on_event_frame: Callable[[str, dict[str, Any]], None],
    ) -> Optional[str]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        headers = self._auth_headers(credential, accept="text/event-stream")
        headers["Content-Type"] = "application/json"
        try:
            conn.request("POST", req_path, body=body, headers=headers)
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = resp_headers.get("request-id") or resp_headers.get("x-request-id")
            if resp.status >= 400:
                raw = resp.read(65536)
                raise self.normalize_http_error(resp.status, resp_headers, raw)

            current_event = "message"
            while True:
                if cancellation.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "Anthropic stream cancelled.", retryable=False, provider_request_id=req_id)
                line = resp.readline(MAX_STREAM_FRAME_BYTES + 1)
                if not line:
                    break
                if len(line) > MAX_STREAM_FRAME_BYTES:
                    raise ProviderError("provider-response-too-large", "Anthropic stream frame exceeded size limit.", retryable=False, provider_request_id=req_id)
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded:
                    continue
                if decoded.startswith("event:"):
                    current_event = decoded[6:].strip()
                    continue
                if not decoded.startswith("data:"):
                    continue
                data_str = decoded[5:].strip()
                try:
                    frame = json.loads(data_str)
                except Exception as exc:
                    raise ProviderError("provider-protocol-error", "Malformed SSE JSON frame from Anthropic.", retryable=False, provider_request_id=req_id) from exc
                if isinstance(frame, dict):
                    evt_type = str(frame.get("type") or current_event)
                    on_event_frame(evt_type, frame)
                    if evt_type == "message_stop":
                        break
            return req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Anthropic stream timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Anthropic stream connection failed.", retryable=True) from exc
        finally:
            conn.close()
