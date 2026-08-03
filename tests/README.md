# tests/ (root cross-system test directory)

> **Purpose:** Tests that span multiple applications, services, packages, or runtimes
> **Status:** Test Boundary Reserved
> **Owner Phase:** Phase 10+ (integration), Phase 17 (comprehensive)
> **ForgeMind tests location:** Repository root `tests/` (NOT this directory)

---

## IMPORTANT: Existing ForgeMind Tests Are NOT Here

The existing ForgeMind Studio test suite is located at the **repository root** `tests/`
directory (alongside `main.py`, `src/`, etc.). That directory is completely separate from
this root-level `tests/` directory.

**Do not confuse these two directories.**

---

## Purpose

This root-level `tests/` directory is for tests that require **multiple components** running
together — tests that cannot live with a single application, service, or package because they
cross component boundaries.

## Test Ownership Rules

| Test Type | Location |
|---|---|
| ForgeMind unit and smoke tests | Repository root `tests/` (existing, unchanged) |
| Desktop unit tests | `apps/desktop/tests/` (future) |
| Desktop component tests | `apps/desktop/tests/` (future) |
| Backend unit tests | `services/sovereign-backend/tests/` (future) |
| Backend integration tests | `services/sovereign-backend/tests/` (future) |
| Package tests | Alongside each package (future) |
| Cross-system integration | `tests/integration/` (this directory) |
| Full end-to-end workflows | `tests/end-to-end/` (this directory) |
| Security and policy tests | `tests/security/` (this directory) |
| Performance benchmarks | `tests/performance/` (this directory) |

## Subdirectories

| Directory | Purpose | Owner Phase |
|---|---|---|
| `tests/integration/` | Cross-component integration tests | Phase 10+ |
| `tests/end-to-end/` | Full user-workflow Playwright tests | Phase 10+ |
| `tests/security/` | Security and policy tests | Phase 16-17 |
| `tests/performance/` | Performance and resource benchmarks | Phase 15-17 |

## Current State

No cross-system tests exist. Test boundary established in Phase 2 Step 7.
