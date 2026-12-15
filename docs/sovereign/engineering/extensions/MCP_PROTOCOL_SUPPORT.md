# MCP Protocol Support

- **Supported Pinned Versions**: `2026-07-28` (current stateless specification using `server/discover` and `MCP-Protocol-Version`) and `2025-11-25`.
- **Unknown Versions**: Rejected with `UnsupportedMcpProtocolError`.
- **Deprecated Transports**: Legacy HTTP+SSE is not supported; remote servers must use HTTPS Streamable HTTP (`https-remote`).
