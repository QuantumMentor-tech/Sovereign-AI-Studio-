# ADR-009: Secrets and Identity

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio manages provider API keys, plugin credentials, and a session
authentication token. These secrets must be protected from exfiltration, must never reach
the renderer process, must never appear in logs, and must survive application restarts
without being stored insecurely.

## Decision

Store provider credentials in the **OS credential manager** (Windows Credential Manager,
macOS Keychain, Linux libsecret). Use an **encrypted file fallback** only when the OS
manager is unavailable. Session authentication token is held **in memory only** by
Electron main and the Python backend — never persisted, never passed to renderer.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| SQLite plaintext storage | Credentials readable by any process that can open the database file |
| SQLite with application-level encryption | Complex key management; encrypted column doesn't match OS standard for credential protection |
| Environment variables | Visible to all child processes; insecure for persistent storage |
| Local .env file | Readable by any process with file access |
| Keytar (Electron library) | Valid OS credential manager wrapper — likely implementation library for ADR |

## Secrets Rules

- Provider API keys: stored in OS credential manager, never in SQLite, never in renderer, never in logs
- Session token: generated at launch, held in memory by Electron main and backend, invalidated on close
- Plugin credentials: stored in OS credential manager per plugin
- Crash reports: must not contain credential values, session tokens, or private prompts
- Diagnostic exports: must not contain credential values
- Log files: must not contain credential values (structured logging with sensitive field redaction)

## Encrypted Fallback

When OS credential manager is unavailable:
- Use AES-256-GCM encryption
- Derive key from machine-specific identifier (hardware UUID or platform equivalent)
- Store encrypted file in platform-appropriate location
- Document this fallback clearly to users as less secure than OS credential manager

## Validation Plan

- Phase 4: Verify renderer devtools cannot access session token
- Phase 4: Verify provider key never appears in any log level
- Phase 4: Verify key stored in OS credential manager (not SQLite) on all three platforms
- Phase 4: Verify encrypted fallback works on systems without OS credential manager

## Revisit Conditions

- OS credential manager API changes on a supported platform
- A security audit identifies a weakness in the encrypted fallback approach
