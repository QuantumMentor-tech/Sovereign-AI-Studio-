# Provider Security, Privacy, Cost, and Emergency Stop Policy (Step 43)

1. **Credential Ownership**: Electron main owns the encrypted vault (`provider-credentials.vault`) and activates short-lived opaque 15-minute leases in the backend in-memory broker.
2. **Global Kill Switch & Emergency Stop**: External providers default to disabled (`external_providers_enabled = false`). Emergency Stop (`Stop All External AI Activity`) disables external providers, clears all in-memory credential leases, and records a metadata-only audit event.
3. **Outbound Privacy Controls**: High-confidence secret scanning (PEM keys, Bearer headers, provider key prefixes, DB credentials, active vault secrets) and local filesystem path detection run before outbound requests.
4. **Usage Ledger, Pricing & Budgets**: Only metadata (token counts, status, estimated cost, cost confidence) is persisted. Prompts and responses are never stored in usage or audit tables.
