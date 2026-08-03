# ADR-007: Tool Sandbox

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Agents need controlled access to tools (file system, terminal, Git, browser). These tools
carry significant risk — a misconfigured or compromised tool could damage user files, execute
arbitrary commands, or exfiltrate data. The tool architecture must be permission-classified
and sandboxed without requiring container infrastructure on initial release.

## Decision

Use a **per-tool permission class system** with **isolated worker processes** for
tool execution. Each tool declares its permission class. High-risk tools run in separate
processes with workspace-scoped access. Approval is required for write and destructive operations.

Permission classes defined (from lowest to highest risk):
`no_side_effects` → `read_only` → `local_write` → `destructive_local` →
`network_read` → `network_write` → `account_action` → `high_risk` → `restricted`

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| No sandbox — tools run in main backend | Any tool escape affects the entire backend process |
| Full container isolation (Docker/Podman) | Container runtime is not available on all target environments (Windows, macOS non-server) |
| WebAssembly sandbox | Excellent isolation but limits tool expressiveness significantly |
| VM-based isolation | Far too heavyweight for a desktop application |

## Benefits

- Process-level isolation prevents tool failures from affecting the main backend
- Permission classes give users and administrators clear visibility into tool risk
- Workspace scope enforcement prevents directory traversal
- Approval gate at the Policy Engine level (before execution) provides user control
- Process isolation enables future hardening (namespaces, cgroups) without changing the tool API

## Terminal Security Requirements

- Working directory restricted to declared workspace
- Command preview shown to user before execution
- Command policy evaluation (allowlist or rule-based)
- Environment filtering (no credential vars passed to shell)
- Timeout enforced
- Output capture limited
- Process tree terminated on cancellation or timeout
- Network blocked by default (opt-in with explicit approval)

## Validation Plan

- Phase 7: Workspace scope enforcement test — attempt file access outside workspace
- Phase 7: Terminal command injection test — crafted agent input in terminal tool
- Phase 7: Tool cancellation state test — no corruption after cancellation
- Phase 7: Permission class enforcement test — agent with read_only cannot invoke local_write tool

## Revisit Conditions

- Container infrastructure becomes commonly available on target platforms (Docker Desktop)
  and provides better isolation without installer complexity
