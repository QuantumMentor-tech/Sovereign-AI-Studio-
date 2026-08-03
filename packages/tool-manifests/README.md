# packages/tool-manifests/

> **Purpose:** Versioned tool manifest definitions
> **Status:** Reserved
> **Owner Phase:** Phase 7 (tool runtime) and later
> **Planned Package Name:** `@sovereign/tool-manifests`
> **Runtime code allowed now:** No

---

## Purpose

This package will define the versioned, declarative manifest definitions for all
Sovereign AI Studio tools. Manifests declare tool capabilities and constraints —
they are not executable implementations.

## Planned Manifest Fields

Each tool manifest declares:
- Tool ID and version
- Description
- Input schema (JSON Schema)
- Output schema (JSON Schema)
- Permission class (no_side_effects / read_only / local_write / destructive_local / network_read / network_write / account_action / high_risk / restricted)
- Risk level
- Supported platforms
- Timeout in seconds
- Cancellation support
- Rollback support
- Network requirement
- Filesystem scope
- Approval requirement

## Planned Tool Categories

| Category | Examples |
|---|---|
| File tools | `file.read`, `file.write`, `file.delete`, `file.restore` |
| Git tools | `git.status`, `git.commit`, `git.push` |
| Terminal | `terminal.sandboxed` |
| Research | `research.web_search` |
| Document | `document.read`, `document.create` |
| Email | `email.draft`, `email.send` (approval required) |

## Current State

No tool manifests exist. Reserved boundary established in Phase 2 Step 7.

Executable tool implementations belong in `services/sovereign-backend/sovereign/tools/`.
