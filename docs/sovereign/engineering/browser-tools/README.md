# Sovereign AI Studio — Browser and Research Tools (Step 55)

Step 55 adds a secure, research-only public web retrieval and evidence management layer (`browser_tools` and `research_tools`).

## Key Guarantees
- **HTTPS-only default**: `https:` on port 443; `http:` requires explicit approval and displays a warning. All other schemes (`file:`, `data:`, `javascript:`, `ftp:`, `ws:`, `wss:`, etc.) are blocked.
- **SSRF & DNS-rebinding defense**: Rejects localhost, `.local`, single-label hostnames, numeric IP URLs, private/link-local/multicast/CGNAT/cloud-metadata IP ranges, and mixed public+private DNS answer sets. Connects directly to the validated public IP with SNI.
- **No persistent identity or downloads**: Ignores `Set-Cookie`, blocks `Content-Disposition: attachment` and binary/executable types, and bounds response bodies to 5 MiB.
- **Copyright-conscious research storage**: Persists metadata, content digests, bounded excerpts (≤1,000 chars per item, ≤10,000 chars per source), citations, notes, and comparisons — never complete webpage bodies by default.
