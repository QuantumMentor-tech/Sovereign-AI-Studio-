# packages/

> **Purpose:** Reusable, versioned shared packages consumed by applications and services
> **Status:** Reserved
> **Owner Phase:** Phase 3 (design system, contracts) and later
> **Runtime code allowed now:** No

---

## Purpose

The `packages/` directory contains shared packages that are consumed by multiple
applications and services. These packages define shared contracts, UI primitives,
agent definitions, tool definitions, and development configuration.

## Planned Packages

| Directory | Package | Future Name | Owner Phase | Status |
|---|---|---|---|---|
| `packages/contracts/` | IPC and API contracts | `@sovereign/contracts` | Phase 3 | Reserved |
| `packages/design-system/` | UI component library | `@sovereign/design-system` | Phase 3 | Reserved |
| `packages/agent-manifests/` | Agent definitions | `@sovereign/agent-manifests` | Phase 6+ | Reserved |
| `packages/tool-manifests/` | Tool definitions | `@sovereign/tool-manifests` | Phase 7+ | Reserved |
| `packages/shared-config/` | Dev configuration | `@sovereign/shared-config` | Phase 2 Step 8 | Reserved |

## Package Rules

- Packages must have a focused, single responsibility
- Packages must not depend on applications
- Packages must not depend on concrete service implementations
- Shared contracts must remain framework-neutral where possible
- Circular package dependencies are **forbidden**
- Package dependency direction must be documented

## Current State

No package source code exists in this directory. Reserved boundary established in Phase 2 Step 7.
