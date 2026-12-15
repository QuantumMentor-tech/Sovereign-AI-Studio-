# Plugin Signature and Publisher Trust

- Verifies SHA-256 of every payload file against `checksums.json`.
- Verifies `signature.json` against trusted publisher keys (`trusted-publisher-signature`, `untrusted-valid-signature`, `missing-signature`, `invalid-signature`, `revoked-signature`).
- Missing signatures are quarantined; invalid signatures are rejected and quarantined.
