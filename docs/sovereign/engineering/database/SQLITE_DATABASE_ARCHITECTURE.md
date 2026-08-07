# SQLite Database Architecture

**Phase 5 Step 25**

## Ownership Boundary

```
Renderer          → sanitized status only (via health IPC)
Electron Main     → supplies trusted data directory via child environment
Python Backend    → sqlite3 (stdlib) — exclusive database owner
Local Database    → sovereign.sqlite3 in SOVEREIGN_BACKEND_DATA_DIR
```

## Database File

- **Filename:** `sovereign.sqlite3` (fixed, not renderer-configurable)
- **Location:** `SOVEREIGN_BACKEND_DATA_DIR/sovereign.sqlite3` (trusted app data directory)
- **Journal mode:** WAL (write-ahead logging)
- **Foreign keys:** ON
- **Busy timeout:** 5,000ms (configurable via `SOVEREIGN_BACKEND_SQLITE_BUSY_TIMEOUT_MS`)

## Connection Model

- Short-lived connections per operation/transaction boundary
- `sqlite3.Row` row factory
- Always closed after use
- No global connection created on module import
- Blocking SQLite work via `asyncio.to_thread` from async paths

## Write Serialization

One `asyncio.Lock` per `DatabaseManager` instance. All writes acquire the lock before proceeding. Reads use independent short-lived connections.

## Migration Architecture

- SHA-256 checksums per migration
- Applied atomically with `BEGIN IMMEDIATE` to prevent races
- Fresh database: all migrations applied on first bootstrap
- Existing database: validated and optionally migrated
- Future schema: rejected (never downgraded)
- Checksum mismatch: rejected

## Initial Schema (v1)

Only system tables:
- `sovereign_schema_migrations` — version, name, checksum, applied_at, application_version
- `sovereign_database_metadata` — database_id, created_at, schema_version

No domain tables (jobs, users, projects, etc.) — those belong to later Phase 5 steps.
