# Step 43: Secure-Storage Architecture Decision Record

- **Review Date**: 2026-12-10
- **Electron Version**: 43.1.0
- **Approved APIs**: `safeStorage.isAsyncEncryptionAvailable`, `encryptStringAsync`, `decryptStringAsync` (with sync fallback), `getSelectedStorageBackend`.
- **Platform Behavior**:
  - **Windows**: DPAPI (`dpapi`)
  - **macOS**: Keychain (`keychain`)
  - **Linux**: `gnome_libsecret` / `kwallet` / `kwallet5` / `kwallet6`; `basic_text` and `unknown` are explicitly refused for persistent storage and fall back to `session-only` in-memory storage with a user warning.
- **Boundary**: Renderer never receives plaintext secrets, encrypted blobs, key prefixes/suffixes, or vault file paths.
