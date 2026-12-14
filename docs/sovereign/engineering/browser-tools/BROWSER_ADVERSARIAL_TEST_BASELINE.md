# Browser Adversarial Test Baseline (Step 55)

Verified in `services/sovereign-backend/tests/test_browser_research_step55.py` and `apps/desktop/tests/unit/browser-research-step55.test.tsx`:
- Localhost, `.local`, single-label, wildcard, credentialed, and numeric-IP URLs are rejected.
- Private IPv4/IPv6, link-local, CGNAT, cloud metadata (`169.254.169.254`), and IPv4-mapped IPv6 addresses are rejected.
- Mixed public+private DNS answers and DNS rebinding targets are rejected.
- Redirect loops (>5) and redirects to `127.0.0.1` are blocked.
- `file:`, `data:`, `javascript:`, `ftp:`, `ws:` schemes and non-default ports are blocked.
- `Content-Disposition: attachment` returns `download-blocked`.
- `script` tags and `javascript:` links are stripped during non-executing HTML parsing.
- `Set-Cookie` and `Cookie`/`Authorization` headers are excluded.
- Excerpts >1,000 chars and unauthenticated/cancelled sessions are rejected.
- Desktop UI exposes no cookie editor, header editor, JS console, download control, or form submission.
