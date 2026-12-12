# Protected and Binary File Policy

- `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa`, `id_ed25519`, `.aws/*`, `.npmrc`, `.pypirc`, `.netrc`, `.git`, `.sovereign-internal`, and secret-signature files are blocked.
- Binary files (NUL bytes or invalid UTF-8) cannot be read, patched, or written by text tools.
