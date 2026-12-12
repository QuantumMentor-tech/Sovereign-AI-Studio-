# Sandbox Backend Architecture

- Supported backend types: `container`, `linux-bubblewrap`, `windows-restricted-process`, `macos-restricted-process`, `test-fake`.
- Selection precedence: `verified-isolated` (container / bwrap) first; `restricted-host-process` only for narrow read-only capability probes.
