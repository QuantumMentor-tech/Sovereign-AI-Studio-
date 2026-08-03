# ADR-010: Plugin and MCP Integration

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio may benefit from extensibility via plugins and MCP (Model Context
Protocol) servers. However, third-party code introduces significant security risks. Plugins
must not be able to access backend internals, and MCP integrations must not be automatically
trusted.

## Decision

Use a **capability manifest plugin system** where plugins declare all capabilities upfront
and run in isolated worker processes. MCP integration is supported as a **controlled optional
integration** through a dedicated adapter — not as an automatic trust channel.

No public plugin marketplace is required for version 1.0.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Direct module import for plugins | Plugin code executes in main process — no isolation |
| Shell scripts for plugins | Limited expressibility; difficult capability declaration |
| No plugin support | Limits extensibility; makes third-party integrations impossible |
| Automatic MCP trust | MCP servers could expose harmful tools or exfiltrate data without declaration |

## Plugin Rules

1. Every plugin must have a manifest declaring all capabilities, permissions, tool definitions, and publisher information
2. Plugins run in isolated subprocess workers (same isolation as tool workers)
3. Users must explicitly approve each plugin installation — capability manifest shown during approval
4. Plugin capabilities are frozen at install time — no runtime expansion
5. Plugin updates that change capabilities require re-approval
6. Plugins can be disabled or uninstalled independently
7. All plugin tool calls go through the standard tool registry and audit pipeline
8. Plugin failures must not affect the main backend process
9. Plugin credentials stored in OS credential manager (never in plugin code)

## MCP Rules

1. MCP servers are not automatically trusted
2. Each MCP server must be explicitly registered and user-approved
3. Every tool exposed by an MCP server is permission-classified before use
4. Tool input/output schemas are validated at integration time
5. Network-accessible MCP servers require user approval for network access
6. MCP server processes have explicit lifecycle management (start/stop)
7. All MCP tool calls appear in the audit log
8. Each MCP server can be disabled independently

## Validation Plan

- Phase 13: Verify plugin runs in isolated process (failure doesn't crash backend)
- Phase 13: Verify plugin cannot access backend internals
- Phase 13: Verify capability manifest is shown to user before approval
- Phase 13: Verify MCP server tools appear in audit log
- Phase 13: Verify MCP server can be disabled independently

## Revisit Conditions

- A plugin architecture standard emerges that provides better security primitives
- Public plugin marketplace becomes a product priority (requires additional governance)
