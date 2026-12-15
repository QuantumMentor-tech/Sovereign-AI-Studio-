# MCP Capability Normalization

- **Tools**: Normalized to `mcp.<server_id>.<tool_name>`, bounded to 500 tools/server and 256 KiB schemas. Sovereign policy calculates risk and permissions; server-claimed risk is ignored. Disabled by default.
- **Resources**: Classified as `text`, `structured-data`, `binary-metadata`, or `unknown` (max 5,000/server). Unsafe URIs (`javascript:`, `data:`) are rejected. No automatic ingestion.
- **Prompts**: Marked `untrusted_external=True` (max 500/server); never injected into system instructions.
