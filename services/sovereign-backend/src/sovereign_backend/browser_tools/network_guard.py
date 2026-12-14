"""
Unified network guard combining URL policy, hostname/IDNA, DNS resolution,
IP policy, and DNS-rebinding defense before every connection.
"""
from __future__ import annotations

from dataclasses import dataclass

from sovereign_backend.browser_tools.dns_policy import DnsPolicyResolver, ResolvedTarget
from sovereign_backend.browser_tools.models import UrlInspectionResult
from sovereign_backend.browser_tools.url_policy import validate_and_normalize_url


@dataclass(frozen=True)
class ApprovedConnectionTarget:
    normalized_url: str
    display_url: str
    scheme: str
    hostname: str
    port: int
    resolved: ResolvedTarget
    http_warning: bool


class NetworkGuard:
    def __init__(self, dns_resolver: DnsPolicyResolver | None = None) -> None:
        self.dns = dns_resolver or DnsPolicyResolver()

    def inspect_url(self, raw_url: str, *, allow_http: bool = False) -> UrlInspectionResult:
        try:
            norm, disp, host, port, http_warn = validate_and_normalize_url(
                raw_url, allow_http=allow_http
            )
            scheme = "http" if http_warn else "https"
            return UrlInspectionResult(
                valid=True,
                normalized_url=norm,
                display_url=disp,
                hostname=host,
                scheme=scheme,
                port=port,
                http_warning=http_warn,
                blocked_reason=None,
            )
        except Exception as exc:
            return UrlInspectionResult(
                valid=False,
                normalized_url=None,
                display_url=None,
                hostname=None,
                scheme=None,
                port=None,
                http_warning=False,
                blocked_reason=str(exc),
            )

    def authorize_connection(
        self,
        raw_url: str,
        *,
        allow_http: bool = False,
        force_dns_refresh: bool = True,
    ) -> ApprovedConnectionTarget:
        norm, disp, host, port, http_warn = validate_and_normalize_url(
            raw_url, allow_http=allow_http
        )
        scheme = "http" if http_warn else "https"
        resolved = self.dns.resolve(host, port, force_refresh=force_dns_refresh)
        return ApprovedConnectionTarget(
            normalized_url=norm,
            display_url=disp,
            scheme=scheme,
            hostname=host,
            port=port,
            resolved=resolved,
            http_warning=http_warn,
        )
