"""
Strict TLS configuration for Step 55.
Certificate verification and hostname checking are always enabled; TLS 1.2 minimum.
"""
from __future__ import annotations

import ssl


def create_strict_ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx
