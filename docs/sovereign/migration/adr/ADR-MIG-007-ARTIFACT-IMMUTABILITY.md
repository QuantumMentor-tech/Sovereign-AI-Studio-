# ADR-MIG-007: Legacy Artifact Immutability

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

ForgeMind Studio produces artifacts (tokenizer files, binary shards, model checkpoints, configuration files) that may represent weeks or months of user work. Accidental overwriting of these artifacts during migration would be irreversible and catastrophic.

## Decision

All existing ForgeMind artifacts are treated as immutable during migration. No migration operation may overwrite, rename, or delete an existing artifact without: explicit user approval, a backup of the original with a verified hash, and a defined rollback path for the artifact.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Create backups automatically | Doubles storage; may not be approved for private data |
| Convert in-place | Irreversible; one bug destroys years of work |
| Mark artifacts as read-only at OS level | Platform-specific; not reliable across all environments |

## Benefits

- Users never lose artifacts to migration bugs
- Rollback always has source material
- Migration can be retried without consequence

## Risks

- New and old artifacts coexist, requiring registry management
- Users may have stale artifact references if paths change

## Compatibility Impact

Immutability enforces C0 for all existing artifacts during migration.

## Data Impact

Original artifacts preserved at original paths. New versions created at new paths.

## Security Impact

Checkpoints: `weights_only=True` must be used in all loading code (addresses MIG-RISK-026).

## Rollback Impact

Rollback restores use of original artifact at original path. Converted artifact archived.

## Validation

Artifact hash recorded before and after every operation. Hash comparison in CI.

## Revisit Conditions

If a format becomes a security vulnerability (e.g., unsafe pickle format with no safe alternative), targeted conversion with explicit approval may be required.
