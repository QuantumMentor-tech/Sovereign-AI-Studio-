"""
OpenAI HTTP transport layer — Step 39.
Isolates endpoint paths, HTTP headers, SSL validation, redirects disabled,
bounded frame/body sizes, and error normalization.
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
    "OPENAI_OFFICIAL_ORIGIN",
    "OPENAI_API_VERSION",
    "MAX_CATALOG_BYTES",
    "MAX_RESPONSE_BYTES",
    "MAX_STREAM_FRAME_BYTES",
    "OpenAITransport",
]

OPENAI_OFFICIAL_ORIGIN = "https://api.openai.com"
OPENAI_API_VERSION = "v1"
MAX_CATALOG_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_RESPONSE_BYTES = 1 * 1024 * 1024  # 1 MiB
MAX_STREAM_FRAME_BYTES = 256 * 1024  # 256 KiB


class OpenAITransport:
    def __init__(
        self,
        *,
        base_origin: str = OPENAI_OFFICIAL_ORIGIN,
        allow_test_loopback: bool = False,
        connect_timeout: float = 10.0,
        read_timeout: float = 30.0,
    ) -> None:
        self._base_origin = base_origin.rstrip("/")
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
        req_id = headers.get("x-request-id") or headers.get("X-Request-Id")
        retry_after: Optional[float] = None
        ra_raw = headers.get("retry-after") or headers.get("Retry-After")
        if ra_raw:
            try:
                retry_after = float(ra_raw)
            except ValueError:
                retry_after = None

        err_code = ""
        err_type = ""
        try:
            parsed = json.loads(body_bytes.decode("utf-8", errors="replace"))
            if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
                err_code = str(parsed["error"].get("code") or "")
                err_type = str(parsed["error"].get("type") or "")
        except Exception:
            pass

        if status == 401:
            return ProviderError("provider-authentication-failed", "OpenAI authentication failed.", retryable=False, provider_request_id=req_id)
        if status == 403:
            return ProviderError("provider-permission-denied", "OpenAI permission denied.", retryable=False, provider_request_id=req_id)
        if status == 404:
            return ProviderError("provider-model-not-found", "Requested OpenAI model was not found.", retryable=False, provider_request_id=req_id)
        if status == 429:
            if "insufficient_quota" in err_code or "insufficient_quota" in err_type:
                return ProviderError("provider-quota-exhausted", "OpenAI quota exhausted.", retryable=False, provider_request_id=req_id)
            return ProviderError("provider-rate-limited", "OpenAI rate limit reached.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
        if status == 400 or status == 422:
            return ProviderError("provider-invalid-request", "OpenAI rejected the request parameters.", retryable=False, provider_request_id=req_id)
        if status >= 500:
            return ProviderError("provider-unavailable", "OpenAI service is temporarily unavailable.", retryable=True, provider_request_id=req_id)
        return ProviderError("provider-protocol-error", f"Unexpected OpenAI HTTP status {status}.", retryable=False, provider_request_id=req_id)

    def get_json(self, path: str, credential: str, *, max_bytes: int = MAX_CATALOG_BYTES) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        try:
            conn.request(
                "GET",
                req_path,
                headers={
                    "Authorization": f"Bearer {credential}",
                    "Accept": "application/json",
                },
            )
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Provider response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise self.normalize_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from OpenAI.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected OpenAI JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "OpenAI request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "OpenAI network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_json(self, path: str, credential: str, payload: dict[str, Any], *, max_bytes: int = MAX_RESPONSE_BYTES) -> tuple[dict[str, Any], Optional[str]]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                req_path,
                body=body,
                headers={
                    "Authorization": f"Bearer {credential}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
            )
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError("provider-response-too-large", "Provider response exceeded size limit.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise self.normalize_http_error(resp.status, headers, raw)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from OpenAI.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected OpenAI JSON payload shape.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "OpenAI request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "OpenAI network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_sse(
        self,
        path: str,
        credential: str,
        payload: dict[str, Any],
        cancellation: ProviderCancellationToken,
        on_frame: Callable[[dict[str, Any]], None],
    ) -> Optional[str]:
        url = f"{self._base_origin}{path}"
        conn, req_path = self._open_connection(url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                req_path,
                body=body,
                headers={
                    "Authorization": f"Bearer {credential}",
                    "Content-Type": "application/json",
                    "Accept": "text/event-stream",
                },
            )
            resp = conn.getresponse()
            if 300 <= resp.status < 400:
                raise ProviderError("provider-protocol-error", "HTTP redirects are disabled for providers.", retryable=False)
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            if resp.status >= 400:
                raw = resp.read(65536)
                raise self.normalize_http_error(resp.status, headers, raw)

            while True:
                if cancellation.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "OpenAI stream cancelled.", retryable=False, provider_request_id=req_id)
                line = resp.readline(MAX_STREAM_FRAME_BYTES + 1)
                if not line:
                    break
                if len(line) > MAX_STREAM_FRAME_BYTES:
                    raise ProviderError("provider-response-too-large", "OpenAI stream frame exceeded size limit.", retryable=False, provider_request_id=req_id)
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded or not decoded.startswith("data:"):
                    continue
                data_str = decoded[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    frame = json.loads(data_str)
                except Exception as exc:
                    raise ProviderError("provider-protocol-error", "Malformed SSE JSON frame from OpenAI.", retryable=False, provider_request_id=req_id) from exc
                if isinstance(frame, dict):
                    on_frame(frame)
            return req_id
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "OpenAI stream timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "OpenAI stream connection failed.", retryable=True) from exc
        finally:
            conn.close()
