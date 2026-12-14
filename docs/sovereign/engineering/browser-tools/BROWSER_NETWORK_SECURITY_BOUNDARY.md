# Browser Network Security Boundary

```text
Approved Research Plan Step (Step 48 Grant)
        ↓
URL & Hostname Policy (HTTPS default, no credentials, IDNA normalized)
        ↓
DNS Resolution & IP Policy (public IPs only, mixed-set rejection)
        ↓
Pinned Socket + Strict TLS 1.2+ (SNI + Host header, no redirect bypass)
        ↓
Content-Type & Attachment Guard (no downloads, <= 5 MiB)
        ↓
Non-Executing HTML Parser & Bounded Text Extractor
        ↓
Evidence, Citation & Comparison Records
```
