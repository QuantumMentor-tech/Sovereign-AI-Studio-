"""
Google Gemini HTTP transport boundary — Step 41.
Isolates endpoint paths, v1beta surface, x-goog-api-key header, SSL validation,
redirects disabled, bounded frame/body sizes, and error normalization.
Never puts credentials in URLs or query parameters. Never logs credentials or payloads.
"""
from __future__ import annotations
import http.client
import json
import ssl
from typing import Any, Callable, Optional
from urllib.parse import quote, urlparse

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.gemini.error_mapping import normalize_gemini_http_error
from sovereign_backend.providers.gemini.models import (
    CONNECT_TIMEOUT_SECONDS,
    GEMINI_API_VERSION,
    MAX_CATALOG_RESPONSE_BYTES,
    MAX_RESPONSE_BYTES,
    MAX_STREAM_FRAME_BYTES,
    READ_TIMEOUT_SECONDS,
)
from sovereign_backend.providers.models import ProviderError
from sovereign_backend.providers.network_policy import validate_provider_url

__all__ = ["GEMINI_OFFICIAL_ORIGIN", "GeminiTransport"]

GEMINI_OFFICIAL_ORIGIN = "https://generativelanguage.googleapis.com"


class GeminiTransport:
    def __init__(
        self,
        *,
        base_origin: str = GEMINI_OFFICIAL_ORIGIN,
        api_version: str = GEMINI_API_VERSION,
        allow_test_loopback: bool = False,
        connect_timeout: float = CONNECT_TIMEOUT_SECONDS,
        read_timeout: float = READ_TIMEOUT_SECONDS,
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

    def _auth_headers(self, credential: str, accept: str = "application/json") -> dict[str, str]:
        return {
            "x-goog-api-key": credential,
            "Accept": accept,
        }

    def list_models_page(
        self,
        credential: str,
        *,
        page_token: Optional[str] = None,
    ) -> tuple[dict[str, Any], Optional[str]]:
        qs = f"?pageToken={quote(page_token, safe='')}" if page_token else ""
        url = f"{self._base_origin}/{self._api_version}/models{qs}"
        return self._get_json(url, credential, max_bytes=MAX_CATALOG_RESPONSE_BYTES)

    def generate_content(
        self,
        model_id: str,
        credential: str,
        payload: dict[str, Any],
    ) -> tuple[dict[str, Any], Optional[str]]:
        safe_model = quote(model_id, safe=".-_")
        url = f"{self._base_origin}/{self._api_version}/models/{safe_model}:generateContent"
        return self._post_json(url, credential, payload, max_bytes=MAX_RESPONSE_BYTES)

    def stream_generate_content(
        self,
        model_id: str,
        credential: str,
        payload: dict[str, Any],
        cancellation: ProviderCancellationToken,
        on_frame: Callable[[dict[str, Any], Optional[str]], None],
    ) -> Optional[str]:
        safe_model = quote(model_id, safe=".-_")
        url = f"{self._base_origin}/{self._api_version}/models/{safe_model}:streamGenerateContent?alt=sse"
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
            req_id = resp_headers.get("x-request-id") or resp_headers.get("x-goog-request-id")
            if resp.status >= 400:
                raw = resp.read(65536)
                raise normalize_gemini_http_error(resp.status, resp_headers, raw)

            while True:
                if cancellation.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "Google Gemini stream cancelled.", retryable=False, provider_request_id=req_id)
                line = resp.readline(MAX_STREAM_FRAME_BYTES + 1)
                if not line:
                    break
                if len(line) > MAX_STREAM_FRAME_BYTES:
                    raise ProviderError("provider-response-too-large", "Google Gemini stream frame exceeded 256 KiB limit.", retryable=False, provider_request_id=req_id)
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded or not decoded.startswith("data:"):
                    continue
                data_str = decoded[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    frame = json.loads(data_str)
                except Exception as exc:
                    raise ProviderError("provider-protocol-error", "Malformed SSE JSON frame from Google Gemini.", retryable=False, provider_request_id=req_id) from exc
                if isinstance(frame, dict):
                    on_frame(frame, req_id)
            return req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Google Gemini stream timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Google Gemini stream connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def _get_json(self, url: str, credential: str, *, max_bytes: int) -> tuple[dict[str, Any], Optional[str]]:
        conn, req_path = self._open_connection(url)
        try:
            conn.request("GET", req_path, headers=self._auth_headers(credential))
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id") or headers.get("x-goog-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Google Gemini response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_gemini_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from Google Gemini.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected Google Gemini JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Google Gemini request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Google Gemini network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def _post_json(self, url: str, credential: str, payload: dict[str, Any], *, max_bytes: int) -> tuple[dict[str, Any], Optional[str]]:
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
            req_id = resp_headers.get("x-request-id") or resp_headers.get("x-goog-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Google Gemini response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_gemini_http_error(resp.status, resp_headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from Google Gemini.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected Google Gemini JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Google Gemini request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Google Gemini network connection failed.", retryable=True) from exc
        finally:
            conn.close()
