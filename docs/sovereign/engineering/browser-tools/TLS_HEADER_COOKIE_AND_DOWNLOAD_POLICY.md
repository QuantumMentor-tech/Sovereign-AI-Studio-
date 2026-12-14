# TLS, Request Header, Cookie, and Download Policy

- **TLS**: `ssl.create_default_context()`, `check_hostname=True`, `verify_mode=CERT_REQUIRED`, minimum `TLSv1.2`. No self-signed bypass.
- **Methods**: `GET` and `HEAD` only. No `POST`, `PUT`, `PATCH`, `DELETE`, form submission, or login flows.
- **Headers**: Fixed allowlist (`Accept`, `Accept-Language`, `User-Agent`, `Cache-Control`, `If-None-Match`, `If-Modified-Since`) with transparent `User-Agent: SovereignAIStudio-Research/1.0 (+local-research)`.
- **Cookies**: No persistent cookies; `Set-Cookie` headers are stripped and never stored or forwarded.
- **Downloads**: `Content-Disposition: attachment` returns `download-blocked`. Binary/executable/archive types are blocked; `application/pdf` is metadata-only.
