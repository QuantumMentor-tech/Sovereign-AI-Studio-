# ADR-MIG-008: Registration-First Database Introduction

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

ForgeMind Studio does not currently use a database. Sovereign AI Studio will introduce SQLite for application state, artifact registry, and audit. Introducing a database does not mean immediately migrating ForgeMind's filesystem-based artifacts into it.

## Decision

The database is introduced with a registration-first strategy: artifact file paths are registered in the database as metadata records, without moving the files. Artifacts remain on the filesystem at their original paths. The database holds the index, not the content.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Move artifacts into SQLite blobs | Violates artifact immutability; enormous size issues for model files |
| Migrate all ForgeMind artifacts to database on first launch | Silent conversion; violates no-automatic-conversion rule |
| SQLite as sole source of truth immediately | Database corruption would make artifacts inaccessible |

## Benefits

- Artifacts remain on filesystem (their natural location)
- Database failure does not make artifacts inaccessible (they have direct filesystem paths)
- No migration risk for existing artifacts
- Registry can be rebuilt from filesystem scan if database corrupts

## Risks

- Registry and filesystem can diverge if artifacts are moved manually
- Database records need updating if artifact paths change

## Compatibility Impact

ForgeMind artifact formats unchanged. Database records are new metadata only.

## Data Impact

No artifact content moves to database. Only paths, hashes, types, and metadata stored.

## Rollback Impact

Database records can be deleted or database restored from backup. Artifacts remain unchanged.

## Validation

Registry rebuild test: delete database, rescan filesystem, confirm all artifacts re-registered correctly.

## Revisit Conditions

If a specific artifact type (e.g., small configuration files) would benefit from database storage, a targeted migration may be planned with explicit approval.
