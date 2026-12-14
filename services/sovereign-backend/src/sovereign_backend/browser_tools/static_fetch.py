"""
Bounded static-fetch HTTP/HTTPS adapter for Step 55.
Connects directly to the validated public IP address (preventing DNS rebinding),
verifies TLS certificates and hostnames strictly, validates every redirect hop,
ignores Set-Cookie headers, and bounds response body reads to 5 MiB.
"""
from __future__ import annotations

import asyncio
import hashlib
import http.client
import socket
from dataclasses import dataclass, field
from typing import Callable
from urllib.parse import urlsplit

from sovereign_backend.browser_tools.content_types import validate_response_content_policy
from sovereign_backend.browser_tools.models import (
    ALLOWED_HTTP_METHODS,
    CONNECT_TIMEOUT_SECONDS,
    HEADER_TIMEOUT_SECONDS,
    MAX_REDIRECTS,
    MAX_RESPONSE_BODY_BYTES,
    STATIC_FETCH_TIMEOUT_SECONDS,
)
from sovereign_backend.browser_tools.network_guard import ApprovedConnectionTarget, NetworkGuard
from sovereign_backend.browser_tools.redirect_policy import validate_redirect_target
from sovereign_backend.browser_tools.request_headers import build_safe_request_headers
from sovereign_backend.browser_tools.tls_policy import create_strict_ssl_context


@dataclass
class RedirectHopInfo:
    hop_index: int
    from_url: str
    to_url: str
    status_code: int
    allowed: bool
    reason: str | None = None


@dataclass
class StaticFetchResponse:
    final_url: str
    hostname: str
    scheme: str
    port: int
    status_code: int
    content_type: str
    metadata_only: bool
    content_length: int
    content_digest: str
    body_text: str
    etag: str | None
    last_modified: str | None
    redirects: list[RedirectHopInfo] = field(default_factory=list)


TransportFn = Callable[[ApprovedConnectionTarget, str, dict[str, str]], tuple[int, dict[str, str], bytes]]


def _default_pinned_transport(
    target: ApprovedConnectionTarget,
    method: str,
    headers: dict[str, str],
) -> tuple[int, dict[str, str], bytes]:
    parsed = urlsplit(target.normalized_url)
    path_and_query = parsed.path or "/"
    if parsed.query:
        path_and_query = f"{path_and_query}?{parsed.query}"

    sock = socket.create_connection(
        (target.resolved.selected_ip, target.port),
        timeout=CONNECT_TIMEOUT_SECONDS,
    )
    try:
        if target.scheme == "https":
            ctx = create_strict_ssl_context()
            sock = ctx.wrap_socket(sock, server_hostname=target.hostname)
        sock.settimeout(HEADER_TIMEOUT_SECONDS)

        conn = http.client.HTTPConnection(target.hostname, target.port, timeout=HEADER_TIMEOUT_SECONDS)
        conn.sock = sock
        req_headers = dict(headers)
        req_headers["Host"] = target.hostname
        req_headers["Connection"] = "close"
        conn.request(method, path_and_query, headers=req_headers)
        resp = conn.getresponse()

        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        # Never forward or store Set-Cookie
        resp_headers.pop("set-cookie", None)

        chunks: list[bytes] = []
        total = 0
        if method != "HEAD" and resp.status not in {301, 302, 303, 307, 308}:
            # Validate content policy before reading body
            validate_response_content_policy(
                content_type_header=resp_headers.get("content-type"),
                content_disposition_header=resp_headers.get("content-disposition"),
            )
            while total < MAX_RESPONSE_BODY_BYTES:
                chunk = resp.read(min(65536, MAX_RESPONSE_BODY_BYTES - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
        return resp.status, resp_headers, b"".join(chunks)
    finally:
        try:
            sock.close()
        except Exception:
            pass


class StaticFetchAdapter:
    def __init__(
        self,
        *,
        guard: NetworkGuard | None = None,
        transport: TransportFn | None = None,
    ) -> None:
        self.guard = guard or NetworkGuard()
        self._transport = transport or _default_pinned_transport

    async def fetch(
        self,
        raw_url: str,
        *,
        method: str = "GET",
        allow_http: bool = False,
        if_none_match: str | None = None,
        if_modified_since: str | None = None,
    ) -> StaticFetchResponse:
        upper_method = method.upper()
        if upper_method not in ALLOWED_HTTP_METHODS:
            raise PermissionError(f"HTTP method '{upper_method}' is prohibited in Step 55.")

        target = self.guard.authorize_connection(raw_url, allow_http=allow_http, force_dns_refresh=True)
        headers = build_safe_request_headers(
            if_none_match=if_none_match,
            if_modified_since=if_modified_since,
        )

        redirects: list[RedirectHopInfo] = []
        current_target = target

        async def _run_loop() -> StaticFetchResponse:
            nonlocal current_target
            for hop in range(MAX_REDIRECTS + 1):
                status, resp_headers, body_bytes = await asyncio.to_thread(
                    self._transport, current_target, upper_method, headers
                )
                if status in {301, 302, 303, 307, 308}:
                    location = resp_headers.get("location", "")
                    next_hop = hop + 1
                    try:
                        next_target = validate_redirect_target(
                            guard=self.guard,
                            current_url=current_target.normalized_url,
                            location_header=location,
                            hop_index=next_hop,
                            allow_http=allow_http,
                        )
                    except Exception as exc:
                        redirects.append(
                            RedirectHopInfo(
                                hop_index=next_hop,
                                from_url=current_target.normalized_url,
                                to_url=location[:500],
                                status_code=status,
                                allowed=False,
                                reason=str(exc),
                            )
                        )
                        raise
                    redirects.append(
                        RedirectHopInfo(
                            hop_index=next_hop,
                            from_url=current_target.normalized_url,
                            to_url=next_target.normalized_url,
                            status_code=status,
                            allowed=True,
                        )
                    )
                    current_target = next_target
                    continue

                mime, metadata_only = validate_response_content_policy(
                    content_type_header=resp_headers.get("content-type"),
                    content_disposition_header=resp_headers.get("content-disposition"),
                )
                digest = hashlib.sha256(body_bytes).hexdigest()
                body_text = "" if (metadata_only or upper_method == "HEAD") else body_bytes.decode("utf-8", errors="replace")
                return StaticFetchResponse(
                    final_url=current_target.normalized_url,
                    hostname=current_target.hostname,
                    scheme=current_target.scheme,
                    port=current_target.port,
                    status_code=status,
                    content_type=mime,
                    metadata_only=metadata_only,
                    content_length=len(body_bytes),
                    content_digest=digest,
                    body_text=body_text,
                    etag=resp_headers.get("etag"),
                    last_modified=resp_headers.get("last-modified"),
                    redirects=redirects,
                )
            raise PermissionError(f"Exceeded maximum redirect limit of {MAX_REDIRECTS}.")

        return await asyncio.wait_for(_run_loop(), timeout=STATIC_FETCH_TIMEOUT_SECONDS)
