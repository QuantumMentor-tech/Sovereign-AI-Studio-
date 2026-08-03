# Sovereign AI Studio Engineering Documentation

> **Directory type:** Engineering foundation and repository governance
> **Status:** Phase 2 Step 7 — Monorepo structure established
> **Current Step:** Phase 2, Step 7: Sovereign AI Studio Monorepo Structure
> **Next Step:** Phase 2, Step 8: Coding Standards and Architecture Conventions

---

## 1. Purpose

This directory contains authoritative engineering documentation for the Sovereign AI Studio
repository structure, package boundaries, directory ownership, dependency rules, and the
ForgeMind legacy root transition policy.

These documents govern all Phase 2 and later implementation work.

---

## 2. Current Engineering Status

| Milestone | Status |
|---|---|
| Monorepo directory skeleton | Complete (Phase 2 Step 7) |
| Workspace manager configured | Not started |
| Package manager configured | Not started |
| TypeScript build tooling | Not started |
| Python backend project | Not started |
| Desktop application | Not started |
| Coding standards | Not started (Phase 2 Step 8) |
| AI agent instruction files | Not started (Phase 2 Step 9) |

---

## 3. Authoritative Documents

| Document | Contents |
|---|---|
| [`MONOREPO_STRUCTURE.md`](MONOREPO_STRUCTURE.md) | Full repository structure, active vs. reserved, validation |
| [`PACKAGE_AND_SERVICE_BOUNDARIES.md`](PACKAGE_AND_SERVICE_BOUNDARIES.md) | Each package and service boundary definition |
| [`DIRECTORY_OWNERSHIP.md`](DIRECTORY_OWNERSHIP.md) | Owner, phase, security classification, allowed content |
| [`DEPENDENCY_DIRECTION_RULES.md`](DEPENDENCY_DIRECTION_RULES.md) | Import rules, forbidden imports, Mermaid diagram |
| [`LEGACY_ROOT_TRANSITION_POLICY.md`](LEGACY_ROOT_TRANSITION_POLICY.md) | ForgeMind root state and future migration requirements |
| [`MONOREPO_MANIFEST.json`](MONOREPO_MANIFEST.json) | Machine-readable structure manifest |

---

## 4. Key Engineering Rules

1. ForgeMind Studio remains at the repository root — do not move it
2. No code is added to reserved directories until their owner phase begins
3. `legacy/forgemind/` is reserved but contains no copied ForgeMind source
4. Every directory has a README explaining its purpose and status
5. No workspace manager, package manager, or build tooling is added until Phase 2 Step 8
6. No new code imports legacy ForgeMind internals without an approved adapter

---

## 5. Next Planned Step

**Phase 2, Step 8: Coding Standards and Architecture Conventions**

Step 8 will define and implement enforceable coding standards, TypeScript configuration,
Python configuration, lint rules, formatter rules, and test configuration.

Phase 2 Step 7 is complete. Phase 2 Step 8 has not been started.
