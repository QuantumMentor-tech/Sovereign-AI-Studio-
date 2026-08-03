# Data and Storage Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Data Domain Separation

The platform separates data into six distinct logical domains to prevent accidental data
co-mingling, simplify backup, enable targeted deletion, and reduce the blast radius of
any single storage failure.

| Domain | Store Type | Sensitivity | User-Deletable |
|---|---|---|---|
| Application state | SQLite | Low–Medium | Partial (projects, messages) |
| Secrets and credentials | OS credential manager / encrypted | Critical | Yes |
| Artifacts (models, checkpoints, indexes) | Filesystem | Medium | Yes |
| Audit metadata | Separate SQLite or append-only store | Medium | With retention policy |
| Cache | Filesystem or in-memory | Low | Yes (rebuilds automatically) |
| Vector/RAG index | Local file-based or SQLite extension | Medium | Yes |

---

## 2. Application Database (SQLite)

**Technology:** SQLite with write-ahead logging (WAL mode) and foreign-key enforcement.

**Schema areas:**

| Schema Area | Key Tables |
|---|---|
| Identity and session | user_profile, sessions, preferences |
| Projects and workspaces | projects, workspaces, workspace_members |
| Conversations | sessions, messages, message_attachments |
| Agent registry | agents, agent_versions, agent_permissions |
| Model registry | models, model_profiles, model_health_checks |
| Provider configuration metadata | providers, provider_usage_records |
| Tool permissions | tool_grants, tool_audit_entries |
| Job management | jobs, job_steps, job_resources |
| Memory metadata | memory_entries, memory_collections, knowledge_collections |
| Audit index | audit_events, audit_summaries |

**Migration rules:**
- All schema changes via versioned migration files
- Migrations are idempotent and tested
- No silent schema mutation on application start
- Migration failures roll back and report to user
- Schema version tracked in a `schema_migrations` table

**Backup rules:**
- WAL checkpoint before backup
- Point-in-time backup using SQLite backup API
- User-triggered backup with optional encryption

---

## 3. Secret Store

**Primary strategy:** OS credential manager
- Windows: Windows Credential Manager (DPAPI-backed)
- macOS: Keychain
- Linux: libsecret / Secret Service API

**Fallback for environments without OS credential manager:**
- AES-256-encrypted file store
- Encryption key derived from user passphrase or machine identity
- Never stored in plaintext
- Never stored in SQLite application database

**Rules:**
- Provider API keys never stored in SQLite
- Provider API keys never appear in application logs
- Provider API keys never passed to the renderer process
- Provider API keys never included in crash reports or exported diagnostics
- Session tokens use in-memory storage only (not persisted to disk)

---

## 4. Artifact Store (Filesystem)

All large binary artifacts are stored on the filesystem, not in SQLite.

| Artifact Type | Default Location | Version Tracked | Sensitivity |
|---|---|---|---|
| Local model files (GGUF, SafeTensors) | `~/.sovereign/models/` (platform default) | Via model registry | Low–Medium |
| NanoText-Core checkpoints | Configurable (ForgeMind default path) | ForgeMind registry | Low |
| Tokenizer files | Configurable (ForgeMind path) | ForgeMind registry | Low |
| Dataset shards | Configurable (ForgeMind path) | ForgeMind registry | Medium |
| Vector indexes | `~/.sovereign/indexes/` | Via knowledge collection registry | Medium |
| Generated documents | Workspace folder | Via job metadata | Variable |
| Backup archives | User-specified path | Via backup service | High |
| Log files | `~/.sovereign/logs/` | Date-rotated | Low–Medium |
| Diagnostic exports | User-specified path | On demand | Medium |

**Artifact record fields:**
- Stable artifact ID
- Artifact type and version
- Owner workspace or project
- Absolute path on disk
- File size and SHA-256 hash
- Sensitivity classification
- Created timestamp
- Source (user-provided, training output, download)
- Retention policy

---

## 5. Audit Store

The audit store is logically separated from the application database to allow:
- Independent retention policies
- Targeted export without exposing app state
- Append-only write pattern where feasible

**Audit event fields:**
- Event ID (UUID)
- Timestamp (UTC ISO)
- Session ID
- Workspace ID
- User action type
- Agent involved
- Model involved
- Tool involved
- Approval decision (if applicable)
- External transfer (provider, data category, approval)
- Result status
- Error class (if applicable)
- Redaction marker (if content was redacted)

**Privacy rules:**
- Full prompt content is NOT stored by default
- Full response content is NOT stored by default
- Only metadata, event type, result, and error class are stored by default
- User may opt in to conversation logging (with explicit consent)
- Audit events are stored locally only
- Audit log export is user-initiated and goes to a user-specified path

---

## 6. Cache Store

**Purpose:** Temporary, rebuildable data that improves performance.

**Examples:**
- Tokenized chunks awaiting embedding
- Recent retrieval results
- Model capability detection results
- Provider model-list cache
- Rendered markdown previews

**Rules:**
- Cache must never be treated as durable
- Cache must be clearable by user at any time
- Cache must not block startup if absent or corrupt
- Cache size is bounded per category
- Cache location is clearly separated from durable data paths

---

## 7. Data Retention and Deletion

| Data Type | Default Retention | User-Deletable | Deletion Behavior |
|---|---|---|---|
| Conversation messages | Session lifetime (configurable) | Yes | Immediate, with optional confirmation |
| Long-term memory | Until user deletes | Yes | Immediate, complete, verified |
| Project memory | Until project deleted | Yes | With project deletion |
| Audit events | 90 days (configurable) | Yes (with confirmation) | Scheduled deletion or immediate |
| Model artifacts | Until user removes | Yes | File deleted + registry entry removed |
| Provider usage records | 30 days (configurable) | Yes | Scheduled deletion |
| Cache | On demand | Yes | Automatic eviction + manual clear |
| Backup archives | User-managed | Yes | User deletes file |

**Deletion contract:**
- Deletion requests are processed immediately for in-memory data
- Database records are hard-deleted, not soft-deleted, on user request
- Filesystem artifacts are securely deleted (overwrite where platform supports it)
- Deletion is confirmed to the user after completion
- Cascading deletes are explicit — no silent cascade without user awareness

---

## 8. Export Controls

| Export Type | Content | Sensitive Content Included? | User Confirmation Required? |
|---|---|---|---|
| Diagnostic export | Logs, metadata, config structure | No — secrets and prompts excluded | No |
| Project export | Messages, files, memory, settings | Depends on project sensitivity | Yes |
| Memory export | Memory entries in portable format | Yes — user chooses what to include | Yes |
| Audit log export | Audit event metadata | No prompt content unless opted in | No |
| Full backup | All platform data | Yes | Yes, with encryption option |

---

## 9. Storage Layout Diagram

```mermaid
graph TB
    subgraph "Application Database (SQLite)"
        A1["Projects & Workspaces"]
        A2["Messages & Sessions"]
        A3["Agent & Model Registry"]
        A4["Tool Permissions"]
        A5["Job Metadata"]
        A6["Memory Metadata"]
        A7["Audit Index"]
    end

    subgraph "Secret Store (OS Credential Manager)"
        B1["Provider API Keys"]
        B2["Plugin Credentials"]
        B3["Sensitive Tokens"]
    end

    subgraph "Filesystem Artifact Store"
        C1["Local Models\n(GGUF, SafeTensors)"]
        C2["ForgeMind Assets\n(Checkpoints, Shards, Tokenizers)"]
        C3["Vector Indexes"]
        C4["Generated Documents"]
        C5["Log Files"]
        C6["Backup Archives"]
    end

    subgraph "Audit Store (Separate SQLite)"
        D1["Audit Events"]
        D2["Transfer Records"]
        D3["Approval Records"]
    end

    subgraph "Cache Store"
        E1["Tokenized Chunks"]
        E2["Retrieval Cache"]
        E3["Provider Model List"]
    end
```
