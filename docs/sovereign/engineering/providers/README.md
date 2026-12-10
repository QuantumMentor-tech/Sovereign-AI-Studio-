# Unified LLM Provider Abstraction — Phase 7, Step 38

This directory documents the unified external LLM provider gateway introduced in Step 38.

## Core Boundaries
- **Single canonical registry**: `ProviderRegistry` rejects duplicate provider IDs.
- **Explicit user confirmation**: `explicit_user_confirmed=True` and `enabled=True` are required before any outbound call.
- **Session-only credentials**: `SessionCredentialStore` keeps credentials in backend memory only; never persisted to SQLite, never returned to renderer, never placed in URLs or logs.
- **Network policy**: HTTPS-only, certificate validation enabled, official origin allowlist, no private/loopback/link-local IP targets.
- **Zero prompt/output persistence**: `sovereign_provider_usage_records` stores only sanitized token counts, status, error category, and duration.
