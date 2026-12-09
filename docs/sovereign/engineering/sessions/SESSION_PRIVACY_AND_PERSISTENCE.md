# Session Privacy and Persistence Policy

**Phase 6, Step 35**

> Session prompts and completed responses are stored locally in the Sovereign database. They are not sent to external providers by this local-runtime feature.

## 1. Local Persistence Rules

- Only approved session data is persisted in `sovereign.sqlite3`: session metadata, system instruction, committed user messages, final assistant messages, safe run metadata, and revisions.
- Never persisted: backend tokens, provider credentials, private model-source paths, executable paths, raw stderr, hidden chain-of-thought, cancelled partial assistant output, or streaming deltas.
- Unsaved drafts exist in renderer React memory only (never `localStorage`, `sessionStorage`, `IndexedDB`, or SQLite).

## 2. Logging & Backup/Export

- Prompt templates, system instructions, user/assistant messages, and stop sequences are never written to logs.
- Portable export excludes session content in Step 35 until a versioned export-format update is approved.
