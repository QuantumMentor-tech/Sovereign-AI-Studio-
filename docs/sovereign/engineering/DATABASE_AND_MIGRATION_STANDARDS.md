# Database and Migration Standards

> **Status:** Defined — Phase 2 Step 8
> **See also:** `docs/sovereign/architecture/DATA_AND_STORAGE_ARCHITECTURE.md`
> **See also:** `docs/sovereign/architecture/adr/ADR-004-LOCAL-DATABASE.md`

---

## 1. Schema Versioning

Every SQLite database schema has a tracked version:

```sql
CREATE TABLE IF NOT EXISTS schema_migrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT NOT NULL UNIQUE,
    applied_at TEXT NOT NULL,
    description TEXT
);
```

**Rules:**
- Schema version must be checked on every application startup
- Unknown schema versions block startup with a clear error
- Downgrade procedures are defined for every migration (restore or rollback strategy)

---

## 2. Migration Standards

**Every migration must:**
- Have a unique, ordered ID (e.g., `001_initial_schema`, `002_add_job_steps`)
- Have a human-readable description
- Be idempotent where technically possible
- Be wrapped in a transaction
- Be tested from both a fresh database and an upgraded database
- Preserve existing data (no silent data loss)

**Destructive migrations (data deletion or column removal) additionally require:**
- A pre-migration backup step
- Explicit user consent or admin approval in the workflow that triggers it
- A documented restore path

---

## 3. SQL Standards

**Always use parameterized queries:**

```python
# Required
cursor.execute(
    "SELECT * FROM jobs WHERE workspace_id = ? AND status = ?",
    (workspace_id, status),
)

# Forbidden — SQL injection risk
cursor.execute(
    f"SELECT * FROM jobs WHERE workspace_id = '{workspace_id}'"
)
```

**Foreign keys must be enabled:**
```python
# Required at connection setup
conn.execute("PRAGMA foreign_keys = ON")
```

**Transactions for multi-step writes:**
```python
with conn:  # SQLite context manager provides transaction
    conn.execute("INSERT INTO jobs ...")
    conn.execute("INSERT INTO job_steps ...")
    conn.execute("UPDATE workspaces SET last_active = ? WHERE id = ?", ...)
```

---

## 4. Database Access Pattern

Use repository interfaces to separate domain logic from database implementation:

```python
class JobRepository(Protocol):
    async def create(self, job: JobCreate) -> Job: ...
    async def get(self, job_id: str) -> Job | None: ...
    async def update_status(self, job_id: str, status: JobStatus) -> None: ...
    async def list_by_workspace(self, workspace_id: str) -> list[Job]: ...

class SQLiteJobRepository:
    def __init__(self, conn: aiosqlite.Connection):
        self._conn = conn

    async def create(self, job: JobCreate) -> Job:
        ...
```

Domain services receive `JobRepository` (the Protocol), not `SQLiteJobRepository`.
This enables testing with in-memory or mock repositories.

---

## 5. Data Classification

Sensitive fields in the database must be classified:

| Classification | Description | Examples |
|---|---|---|
| Public | Shareable metadata | Job status, model name, timestamp |
| Internal | Private operational data | Workspace paths, config references |
| Sensitive | Contains user content | Message text, memory entries |
| Restricted | High-sensitivity data | Credentials metadata (never the value) |

**Retention policy must be defined for each sensitive category.**

---

## 6. No Direct Production Schema Edits

Schema changes must go through the migration system.

**Forbidden:**
- Adding columns directly to a production database with `ALTER TABLE`
- Modifying table definitions outside of migration files
- Running ad-hoc SQL that changes schema or deletes data in production

---

## 7. Migration Testing Requirements

Every migration must pass:

1. **Clean install test:** Migration runs successfully on a brand-new empty database
2. **Upgrade test:** Migration runs successfully on a database with the previous schema version
3. **Idempotency test:** Running the migration twice does not cause errors
4. **Rollback test:** The rollback/restore procedure works and restores expected data
5. **Data integrity test:** Existing data is preserved correctly after migration

---

## 8. Backup Before Destructive Operations

Before any migration that deletes data, removes columns, or restructures existing records:

```python
def backup_database_before_migration(db_path: Path) -> Path:
    """Create a timestamped backup before a destructive migration."""
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = db_path.parent / f"{db_path.stem}_backup_{timestamp}{db_path.suffix}"
    shutil.copy2(db_path, backup_path)
    return backup_path
```

The backup path is recorded in the migration log for recovery reference.
