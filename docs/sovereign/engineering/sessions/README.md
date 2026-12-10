# Prompt, Context, and Session Management

**Phase 6, Step 35**

> Session prompts and completed responses are stored locally in the Sovereign database. They are not sent to external providers by this local-runtime feature.

## Overview

Step 35 introduces local-only prompt templates, generation presets, persistent generation sessions, committed user and assistant messages, adapter-aware token estimation, deterministic context-window planning, non-mutating context preview, and one-shot local session generation (`models.generate-session-response` v1.0).

## Boundaries

- Local-only persistence in `sovereign.sqlite3` (migration v10)
- No external providers, cloud sync, RAG, vector embeddings, tools, or agents
- No token streaming (belongs to Step 36)
- No partial-output persistence on cancellation or failure
- User drafts remain in renderer memory only (no `localStorage`, `sessionStorage`, or `IndexedDB`)
- Prompt and response contents are never logged
