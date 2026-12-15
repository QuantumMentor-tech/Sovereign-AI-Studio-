# MCP Transport Security

- **`stdio-sandboxed`**: Direct executable and argument array (`shell=False`), sanitized environment without provider credentials or backend tokens.
- **`https-remote`**: Enforces Step 55 `NetworkGuard` (HTTPS-only, public IP only, DNS-rebinding defense, redirect validation, no private/localhost/metadata IPs).
- **`test-in-memory`**: Deterministic built-in test server for conformance testing.
