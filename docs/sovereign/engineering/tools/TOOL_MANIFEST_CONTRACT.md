# Tool Manifest Contract

- Static JSON manifests under `tools/manifests/`.
- Symlinks, non-`.json` extensions, and files `> 128 KiB` are rejected.
- `additionalProperties` defaults to `false`; `$ref` is prohibited.
- Output schemas must declare `allowUserContent`, `allowPersistence`, `requiresRedaction`, and `allowExternalTransmission`.
