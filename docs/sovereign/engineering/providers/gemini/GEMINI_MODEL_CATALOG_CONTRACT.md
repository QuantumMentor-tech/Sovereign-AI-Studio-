# Gemini Model Catalog Contract

- Dynamic discovery via `GET /v1beta/models` with `pageToken` pagination.
- In-memory cache: 15-minute TTL, max 500 entries, max 2 MiB response size.
- Failed refresh preserves the last valid catalog labeled `status: "stale"`.
- No hardcoded permanent model list and no context-limit inference from model names.
