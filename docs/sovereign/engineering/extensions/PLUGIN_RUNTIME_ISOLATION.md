# Plugin Runtime Isolation

- Available runtimes in Step 57: `declarative` and `mcp-server-package`. `future-native` remains unavailable.
- No in-process backend imports, no Electron main loading, and no renderer UI injection.
- Crash isolation: 3 runtime crashes quarantine the plugin and revoke its permissions.
