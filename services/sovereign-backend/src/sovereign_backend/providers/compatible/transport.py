"""
Compatible provider HTTP transport — Step 42.
Enforces DNS-rebinding defense before every connection, TLS verification,
redirect blocking, fixed paths (/v1/models, /v1/chat/completions), and Bearer-only auth.
"""
from __future__ import annotations
import http.client
import json
import ssl
from typing import Any, Callable, Optional
from urllib.parse import urlparse

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.compatible.error_mapping import (
    normalize_compatible_http_error,
    redirect_rejected_error,
)
from sovereign_backend.providers.compatible.network_guard import CompatibleNetworkGuard
from sovereign_backend.providers.models import ProviderError

__all__ = ["CompatibleTransport"]

_MAX_CATALOG_BYTES = 2 * 1024 * 1024
_MAX_RESPONSE_BYTES = 1 * 1024 * 1024
_MAX_FRAME_BYTES = 256 * 1024


class CompatibleTransport:
    def __init__(
        self,
        *,
        network_guard: Optional[CompatibleNetworkGuard] = None,
        read_timeout: float = 30.0,
    ) -> None:
        self._guard = network_guard or CompatibleNetworkGuard()
        self._read_timeout = read_timeout

    @property
    def network_guard(self) -> CompatibleNetworkGuard:
        return self._guard

    def _open_connection(self, base_url: str) -> http.client.HTTPConnection:
        norm_url, host, port = self._guard.validate_before_connect(base_url)
        parsed = urlparse(norm_url)
        if parsed.scheme == "https":
            ctx = ssl.create_default_context()
            ctx.check_hostname = True
            ctx.verify_mode = ssl.CERT_REQUIRED
            return http.client.HTTPSConnection(
                host,
                port,
                timeout=self._read_timeout,
                context=ctx,
            )
        return http.client.HTTPConnection(
            host,
            port,
            timeout=self._read_timeout,
        )

    @staticmethod
    def _reject_if_html(headers: dict[str, str], raw: bytes, req_id: Optional[str]) -> None:
        ctype = (headers.get("content-type") or "").lower()
        if "text/html" in ctype or raw.lstrip()[:15].lower().startswith(b"<!doctype html") or raw.lstrip()[:6].lower().startswith(b"<html>"):
            raise ProviderError("provider-protocol-error", "Compatible provider returned HTML instead of JSON.", retryable=False, provider_request_id=req_id)

    def get_models(self, base_url: str, credential: str) -> tuple[dict[str, Any], Optional[str]]:
        conn = self._open_connection(base_url)
        try:
            conn.request("GET", "/v1/models", headers={"Authorization": f"Bearer {credential}", "Accept": "application/json"})
            resp = conn.getresponse()
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            if 300 <= resp.status < 400:
                raise redirect_rejected_error(req_id)
            raw = resp.read(_MAX_CATALOG_BYTES + 1)
            if len(raw) > _MAX_CATALOG_BYTES:
                raise ProviderError("provider-response-too-large", "Compatible provider catalog exceeded 2 MiB.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_compatible_http_error(resp.status, headers)
            self._reject_if_html(headers, raw, req_id)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from compatible provider.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected JSON payload shape from compatible provider.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except ssl.SSLError as exc:
            raise ProviderError("provider-protocol-error", "TLS certificate validation failed.", retryable=False) from exc
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Compatible provider request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Compatible provider network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_chat_completions(self, base_url: str, credential: str, payload: dict[str, Any]) -> tuple[dict[str, Any], Optional[str]]:
        conn = self._open_connection(base_url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                "/v1/chat/completions",
                body=body,
                headers={"Authorization": f"Bearer {credential}", "Content-Type": "application/json", "Accept": "application/json"},
            )
            resp = conn.getresponse()
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            if 300 <= resp.status < 400:
                raise redirect_rejected_error(req_id)
            raw = resp.read(_MAX_RESPONSE_BYTES + 1)
            if len(raw) > _MAX_RESPONSE_BYTES:
                raise ProviderError("provider-response-too-large", "Compatible provider response exceeded 1 MiB.", retryable=False, provider_request_id=req_id)
            if resp.status >= 400:
                raise normalize_compatible_http_error(resp.status, headers)
            self._reject_if_html(headers, raw, req_id)
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ProviderError("provider-protocol-error", "Malformed JSON from compatible provider.", retryable=False, provider_request_id=req_id) from exc
            if not isinstance(data, dict):
                raise ProviderError("provider-protocol-error", "Unexpected JSON payload shape from compatible provider.", retryable=False, provider_request_id=req_id)
            return data, req_id
        except ProviderError:
            raise
        except ssl.SSLError as exc:
            raise ProviderError("provider-protocol-error", "TLS certificate validation failed.", retryable=False) from exc
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Compatible provider request timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Compatible provider network connection failed.", retryable=True) from exc
        finally:
            conn.close()

    def post_chat_completions_sse(
        self,
        base_url: str,
        credential: str,
        payload: dict[str, Any],
        cancellation: ProviderCancellationToken,
        on_frame: Callable[[dict[str, Any]], None],
    ) -> Optional[str]:
        conn = self._open_connection(base_url)
        body = json.dumps(payload).encode("utf-8")
        try:
            conn.request(
                "POST",
                "/v1/chat/completions",
                body=body,
                headers={"Authorization": f"Bearer {credential}", "Content-Type": "application/json", "Accept": "text/event-stream"},
            )
            resp = conn.getresponse()
            headers = {k.lower(): v for k, v in resp.getheaders()}
            req_id = headers.get("x-request-id")
            if 300 <= resp.status < 400:
                raise redirect_rejected_error(req_id)
            if resp.status >= 400:
                raise normalize_compatible_http_error(resp.status, headers)

            while True:
                if cancellation.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "Compatible stream cancelled.", retryable=False, provider_request_id=req_id)
                line = resp.readline(_MAX_FRAME_BYTES + 1)
                if not line:
                    break
                if len(line) > _MAX_FRAME_BYTES:
                    raise ProviderError("provider-response-too-large", "Compatible stream frame exceeded 256 KiB.", retryable=False, provider_request_id=req_id)
                decoded = line.decode("utf-8", errors="replace").strip()
                if not decoded or not decoded.startswith("data:"):
                    continue
                data_str = decoded[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    frame = json.loads(data_str)
                except Exception as exc:
                    raise ProviderError("provider-protocol-error", "Malformed SSE JSON frame from compatible provider.", retryable=False, provider_request_id=req_id) from exc
                if isinstance(frame, dict):
                    on_frame(frame)
            return req_id
        except ProviderError:
            raise
        except ssl.SSLError as exc:
            raise ProviderError("provider-protocol-error", "TLS certificate validation failed.", retryable=False) from exc
        except TimeoutError as exc:
            raise ProviderError("provider-timeout", "Compatible stream timed out.", retryable=True) from exc
        except OSError as exc:
            raise ProviderError("provider-unavailable", "Compatible stream connection failed.", retryable=True) from exc
        finally:
            conn.close()
