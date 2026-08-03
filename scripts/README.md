# scripts/

> **Purpose:** Project automation scripts for development, validation, and maintenance
> **Status:** Reserved
> **Owner Phase:** Phase 2 Step 8 and later
> **Runtime code allowed now:** No
> **Executable scripts allowed now:** No

---

## Purpose

This directory will contain approved project automation scripts used during development,
validation, building, packaging, and maintenance of the Sovereign AI Studio platform.

## Planned Script Categories

| Category | Description | Owner Phase |
|---|---|---|
| Bootstrap | Developer environment setup | Phase 2 Step 8 |
| Validation | Verify repository structure and contracts | Phase 2 Step 7/8 |
| Build coordination | Coordinate builds across apps and services | Phase 3+ |
| Packaging | Coordinate packaging for distribution | Phase 18 |
| Release checks | Pre-release validation automation | Phase 18 |
| Migration helpers | Support controlled ForgeMind migration steps | Phase 15 |
| Cross-platform maintenance | Platform-specific tooling | Phase 2+ |

## Script Rules

- All scripts must be documented with a purpose and usage comment
- Scripts must be non-destructive by default
- Destructive scripts must require explicit confirmation before executing
- Scripts must not embed credentials, API keys, or secrets
- Scripts must be cross-platform or clearly labeled with their platform requirement
- Scripts must support a dry-run mode where the operation is meaningful
- Scripts may not be imported by production runtime code

## Current State

No scripts exist. Reserved boundary established in Phase 2 Step 7.
