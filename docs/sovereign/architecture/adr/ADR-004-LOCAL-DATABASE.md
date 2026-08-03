# ADR-004: Local Database

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio requires persistent local storage for application state, project data,
messages, agent/model registries, job history, memory metadata, and audit events. The
database must be self-contained, require no separate server process, and work on all three
supported platforms.

## Decision

Use **SQLite** with **write-ahead logging (WAL mode)**, **foreign key enforcement**, and
**versioned migrations**. Application code accesses SQLite through repository classes,
not raw SQL in business logic.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| PostgreSQL | Requires a separate server process — incompatible with local-first, no-server-required model |
| MySQL/MariaDB | Same limitation — server process required |
| DuckDB | Excellent for analytics; less mature for general application state; limited community patterns |
| LiteDB (MongoDB-like embedded) | Python ecosystem for this is less mature than SQLite |
| Plain JSON files | No transactions, no queries, no referential integrity |
| localStorage / IndexedDB | Browser APIs — not available in Python backend |

## Benefits

- Zero additional server process
- Bundled with Python standard library (via `sqlite3`)
- Excellent read concurrency with WAL mode
- ACID transactions
- Foreign key enforcement (requires `PRAGMA foreign_keys = ON`)
- Well-understood backup via SQLite backup API
- Supported on all three platforms

## Risks

- Single-writer model can be a bottleneck for high-write scenarios (mitigated by WAL)
- Corruption risk on abrupt shutdown (mitigated by WAL and checkpointing)
- Large blob storage is inefficient (large files stored on filesystem; only metadata in SQLite)

## Migration Strategy

- All schema changes applied via versioned migration files (e.g., `001_initial.sql`, `002_add_jobs.sql`)
- Migration files are idempotent and tested
- `schema_migrations` table tracks applied migrations
- Migration failures roll back via transaction; user shown clear error
- No silent schema mutation on application start

## Separation of Concerns

- Application state, projects, messages: `application.db`
- Audit events: `audit.db` (separate file for independent retention)
- Cache: in-memory or separate rebuildable store
- Secrets: OS credential manager (never SQLite — see ADR-009)
- Large artifacts: filesystem (see `DATA_AND_STORAGE_ARCHITECTURE.md`)

## Validation Plan

- Phase 4: Migration idempotency tests
- Phase 4: WAL mode and transaction boundary tests
- Phase 4: Corruption recovery test (simulate abrupt shutdown)
- Phase 4: Cross-platform SQLite compatibility test

## Revisit Conditions

- Application requires multi-user or server-side synchronization
- SQLite write performance becomes a bottleneck under realistic single-user load
