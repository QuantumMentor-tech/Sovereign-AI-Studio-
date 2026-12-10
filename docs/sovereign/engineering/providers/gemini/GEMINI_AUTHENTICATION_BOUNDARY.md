# Gemini Authentication Boundary

- Credentials enter through `SessionCredentialStore` via Electron main (`window.sovereign.providers.setCredential`).
- Sent only in the `x-goog-api-key` HTTP header to `https://generativelanguage.googleapis.com`.
- Never placed in URLs, query parameters, SQLite, logs, error envelopes, or renderer memory.
