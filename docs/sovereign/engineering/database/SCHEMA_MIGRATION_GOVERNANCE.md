# Schema Migration Governance

**Phase 5 Step 29**

## Overview

Step 29 adds a hardened schema migration governance layer on top of the existing migration engine. It introduces:

- **`sovereign_schema_state`** — singleton row tracking current schema fingerprint and migration status
- **`sovereign_migration_runs`** — audit history of every migration execution
- **`MigrationPlanner`** — read-only plan builder for CLI, API, and settings display
- **`MigrationRunner`** — transactional executor with process-level concurrency protection
- **`MigrationPreflight`** — validation checks before any migration is applied
- **`SchemaFingerprint`** — deterministic SHA-256 of the applied migration set
- **GET /api/v1/database/schema** — safe, auth-gated schema status endpoint
- **GET /api/v1/database/migrations/plan** — safe, auth-gated migration plan endpoint

## Migration v5: migration-governance

Migration v5 (`migration-governance`) creates the two governance tables. It is:

- **Risk:** `additive` — no user data is affected
- **Backup required:** `false`
- **Checksum:** locked (immutable after release)

## Schema State Singleton

One row with `state_id = 'local-schema'` in `sovereign_schema_state`. Updated after every migration and on startup.

Fields: `current_schema_version`, `schema_fingerprint`, `migration_status`, `last_successful_migration_version`, `last_migration_run_id`, `created_at`, `updated_at`.

## Schema Fingerprint

Deterministic SHA-256 of the ordered applied migration set (versions + names + checksums + current schema version). Stable for same set. Truncated to 12 chars for API display — never the full 64-char hash in UI.

## Migration Run History

Every migration execution records a row in `sovereign_migration_runs` with:

- `run_id` (UUID), `from_version`, `target_version`, `status` (`running` → `succeeded` / `failed`)
- `planned_migration_count`, `applied_migration_count`
- `started_at`, `completed_at`, `failure_code`, `application_version`

Failure codes are truncated to 64 chars. No raw SQL, no paths stored.

## Process-Level Concurrency Lock

A `threading.Lock` (`_MIGRATION_LOCK`) prevents concurrent migration runs within the same process. The second attempt immediately raises `database_migration_in_progress`. The lock is always released in a `finally` block.

## Risk Classification

| Value | Meaning |
|-------|---------|
| `additive` | New tables/columns only — safe to auto-apply |
| `column-add` | Adds columns to existing tables |
| `index-add` | Adds indexes to existing tables |
| `destructive` | Drops tables/columns or rewrites data — **blocked from auto-apply** |

Destructive migrations always require explicit operator action.

## Backup Requirements

If a pending migration has `requires_backup = True`, it is blocked unless `verified_backup_available = True` is passed. This gate can only be satisfied by an external backup verification step (not yet implemented in MVP).

## API Endpoints

### GET /api/v1/database/schema

Returns `SchemaStatusResponse` — safe summary of schema state. No path, no database ID, no raw SQL.

### GET /api/v1/database/migrations/plan

Returns `MigrationPlanResponse` — read-only migration plan. Never applies migrations.

Both endpoints require Bearer token authentication. Return 503 when database is unavailable.

## CLI Commands

| Command | Description |
|---------|-------------|
| `sovereign-backend database status` | Show current schema version and status |
| `sovereign-backend database plan` | Read-only migration plan |
| `sovereign-backend database migrate` | Apply pending migrations |
| `sovereign-backend database migrate --dry-run` | Show what would happen without applying |
| `sovereign-backend database verify` | Run PRAGMA integrity_check |

## Security Invariants

- API responses never expose: database path, database ID, raw SQL, full fingerprint, auth token
- `schema_fingerprint_short` is at most 12 characters (not the full 64-char SHA-256)
- Failure codes stored in `sovereign_migration_runs.failure_code` are truncated to 64 chars
- Migration plan is read-only — no mutation via the API
