# Sovereign AI Studio — MCP, Plugin, Permission, and Audit Framework (Step 57)

Step 57 completes Phase 9 by introducing a bounded, permission-aware extensibility framework (`sovereign_backend.extensions`) for MCP client connections and `.sovplugin` packages.

## Key Guarantees
- **No untrusted in-process code**: No plugin code loads in Electron renderer, Electron main, or the primary backend process.
- **Pinned MCP versions**: Supports `2026-07-28` (stateless Streamable HTTP / stdio) and `2025-11-25` only.
- **Quarantine by default**: External MCP servers and unsigned/invalid-signature plugins are quarantined and disabled by default.
- **Exact permissions & audit**: Forbidden permissions (`plugin.database.direct`, `plugin.renderer.inject`, etc.) are rejected; permission expansion on update requires explicit approval; all lifecycle events emit metadata-only audit records.
