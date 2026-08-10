# Backup, Export, Import, and Recovery

**Phase 5 Step 30 — Final Phase 5 Step**

## Overview

Step 30 adds a complete local data-protection and portability system. It provides:

- Full local database backups (`.sovbackup`)
- Sanitized portable data exports (`.sovexport`)
- Non-mutating import planning
- Transactional portable imports
- Full backup validation and restoration
- Mandatory automatic safety backups
- Atomic database replacement with automatic rollback
- Archive path-traversal protection
- One-time native file-selection tokens
- Electron main-process-only path handling

## ⚠ Encryption Warning

**Backup files are not encrypted.** They may contain private local data including registered file names. Store them in a trusted location.

## Architecture

```
Renderer            → sanitized summaries only (no paths, no raw SQL)
Electron Main       → owns dialogs, tokens, path resolution
Python Backend      → owns archive creation, validation, restore logic
SQLite              → online backup API for consistent snapshots
```

## Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| `sovereign-full-backup` v1.0 | `.sovbackup` | Complete database copy (ZIP) |
| `sovereign-portable-export` v1.0 | `.sovexport` | Sanitized user records (ZIP) |

## Contents

- [FULL_BACKUP_FORMAT.md](FULL_BACKUP_FORMAT.md) — Backup archive structure
- [PORTABLE_EXPORT_FORMAT.md](PORTABLE_EXPORT_FORMAT.md) — Export archive structure
- [PORTABLE_IMPORT_POLICY.md](PORTABLE_IMPORT_POLICY.md) — Import merge semantics
- [FULL_RESTORE_AND_ROLLBACK.md](FULL_RESTORE_AND_ROLLBACK.md) — Restore flow
- [ARCHIVE_SECURITY_POLICY.md](ARCHIVE_SECURITY_POLICY.md) — Archive safety rules
- [BACKUP_RECOVERY_API_AND_IPC.md](BACKUP_RECOVERY_API_AND_IPC.md) — API and IPC reference
- [BACKUP_RECOVERY_MANIFEST.json](BACKUP_RECOVERY_MANIFEST.json) — Step 30 manifest
