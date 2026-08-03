# ADR-MIG-004: Separate Versioning Per Subsystem

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

A single version number for the entire platform would make it impossible to reason about compatibility for individual subsystems. Tokenizer format, checkpoint schema, shard format, configuration schema, and API contracts evolve at different rates and have different compatibility implications.

## Decision

Each major subsystem maintains its own version number. A new subsystem version indicates a compatibility boundary. Version numbers are stored with artifacts and schemas.

## Subsystems with Independent Versions

| Subsystem | Version Format | Stored In |
|---|---|---|
| Sovereign platform | `MAJOR.MINOR.PATCH` | `pyproject.toml` / release tag |
| ForgeMind compatibility layer | `compat-MAJOR.MINOR` | Adapter module |
| Agent manifests | `MAJOR.MINOR.PATCH` | Agent manifest JSON |
| Tool manifests | `MAJOR.MINOR.PATCH` | Tool manifest JSON |
| API contracts | `v1`, `v2`, ... | API route prefix |
| Database schema | Integer migration number | `schema_migrations` table |
| Configuration schema | `schema_version: "1.0"` | Config JSON |
| Tokenizer format | `tokenizer_format_version` | Artifact registry record |
| Shard format | Implicit (dtype + meta.json) | `meta.json` |
| Checkpoint format | `checkpoint_version: 1` | Payload dict |
| Model profile | `version` field | Model profile JSON |
| Plugin API | `MAJOR.MINOR` | Plugin manifest |
| Migration manifest | `schema_version: "1.0"` | `MIGRATION_MANIFEST.json` |

## Benefits

- Breaking changes in one subsystem do not require platform version bump
- Users can reason about compatibility for specific artifact types
- Rollback can be targeted to a specific subsystem version

## Risks

- More version fields to manage
- Potential confusion when versions diverge across subsystems

## Compatibility Impact

Version fields enable C2 (versioned translation) and C3 (controlled breaking change).

## Rollback Impact

Artifact version is recorded; specific version can be restored without full platform rollback.

## Validation

CI checks that every artifact created has a version field.

## Revisit Conditions

If subsystem versioning creates more confusion than clarity, a subset may be consolidated.
