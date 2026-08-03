# tooling/

> **Purpose:** Development-only repository tooling that supports the project but is never deployed
> **Status:** Reserved
> **Owner Phase:** Phase 2 Step 8 and later
> **Runtime code allowed now:** No
> **Production imports allowed:** No

---

## Purpose

The `tooling/` directory contains development-only tools that support the repository
structure, code quality, and release process. Tooling code is never imported by
production runtime code.

## Planned Tooling Categories

| Category | Description | Owner Phase |
|---|---|---|
| Custom linters | Project-specific lint rules | Phase 2 Step 8 |
| Schema validators | Validate JSON/YAML manifests and contracts | Phase 2 Step 8 |
| Dependency checkers | Verify dependency direction rules | Phase 2 Step 8 |
| Architecture checkers | Verify import boundary rules | Phase 2 Step 8 |
| License checkers | Verify dependency licensing | Phase 18 |
| Release utilities | Version management and release automation | Phase 18 |

## Critical Rule

**Tooling code must never be imported by production runtime code.**

Tooling is for developers and CI/CD — not for the desktop application, Python backend,
agents, tools, or any user-facing component.

## Current State

No tooling implementations exist. Reserved boundary established in Phase 2 Step 7.
