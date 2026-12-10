# Compatible Provider Architecture

- Database migration v14 (`sovereign_compatible_provider_endpoints`, `sovereign_compatible_provider_model_allowlists`).
- Opaque UUID `compatible_provider_id` per configured endpoint.
- Soft archive/restore (`active` / `archived`, no hard deletion).
- Session-only credentials in `SessionCredentialStore`.
