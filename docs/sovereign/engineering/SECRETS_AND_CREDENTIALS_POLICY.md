# Secrets and Credentials Policy

> **Status:** Defined — Phase 2 Step 10
> **Implementation status:** No credential storage implemented yet. This document defines the policy for all future phases.

---

## 1. Purpose

This document defines how secrets — provider API keys, OAuth tokens, plugin credentials, and
service tokens — are classified, stored, injected, protected, and deleted in Sovereign AI Studio.

---

## 2. Secret Classification

| Class | Examples | Storage | Rotation Required |
|---|---|---|---|
| Provider API key | OpenAI key, Anthropic key, Gemini key | OS credential manager | Yes |
| OAuth access token | Provider OAuth bearer token | OS credential manager | Yes (short-lived) |
| OAuth refresh token | Long-lived refresh token | OS credential manager | Yes |
| Plugin credential | Third-party plugin API credential | OS credential manager | Yes |
| Service token | Internal session token (Electron ↔ Backend) | In-process only (never persisted) | Per session |
| Database encryption key | SQLite encryption key (future) | OS credential manager | On rotation schedule |

---

## 3. Forbidden Storage Locations

Secrets must **never** be stored in:

| Location | Reason |
|---|---|
| Tracked JSON profiles | Committed to Git — public |
| `.env.example` / `.env.test.example` | Committed to Git — public |
| Root `README.md` | Committed to Git — public |
| Engineering documentation | Committed to Git |
| Test fixtures and data | Risk of test output leakage |
| Screenshots and diagnostics | Visual or export leakage |
| Log files (structured or text) | Log aggregation leakage |
| Completion reports / review reports | Committed documents |
| Git history (any commit) | Permanent — cannot be removed safely |
| Renderer-accessible configuration | Renderer is least-trusted process |
| Normal SQLite configuration tables | Not encrypted, accessible to tools |
| Application crash reports | May be sent to external services |

---

## 4. Approved Future Storage

When credential storage is implemented (Phase 4+):

| Platform | Storage Mechanism |
|---|---|
| Windows | Windows Credential Manager (`wincred`) |
| macOS | Keychain Services |
| Linux | Secret Service API (GNOME Keyring, KDE Wallet) |
| Fallback | Encrypted local file (AES-256-GCM, key in OS credential manager) |

The credential store must:
- Store one credential per named service (e.g., `sovereign.provider.openai`)
- Never log credential values
- Support deletion of individual credentials
- Support rotation (update-in-place without disruption)
- Report credential presence (yes/no) without exposing the value

---

## 5. Development Secret Injection

Before the credential manager is implemented, developers may inject secrets through:

1. **Process environment** — set `PROVIDER_API_KEY=xxx` in the shell before running (not persisted, not committed)
2. **Ignored `.env` file** — a local `.env` file in the repository root (ignored by Git via `.gitignore`)
3. **OS credential store** — using a platform credential tool directly
4. **Approved local secret management tool** — e.g., `direnv`, `pass`, or platform equivalents

**Rules for development injection:**
- The `.env` file must never be committed. The `.gitignore` rule `.env` prevents this.
- Developer documentation must warn: never copy secrets into `.env.example` or any tracked file.
- Bootstrap instructions (Phase 2 Step 12) will provide specific guidance.

---

## 6. Production Secret Requirements

In a production deployment:
- All provider credentials must be stored in the OS credential manager.
- No secret may appear in plaintext in any file on disk outside the credential manager.
- The application must check for required credentials at startup and fail gracefully if missing.
- Secrets must never be displayed after initial entry (show presence, not value).
- Secrets must be accessible only to the Sovereign backend process (not the renderer).

---

## 7. Renderer Isolation

**The Electron renderer process must never receive secret values.**

- The renderer may receive a boolean indicating whether a credential is configured.
- The renderer must never receive the credential value itself.
- The Electron main process holds the session token used between the renderer and backend.
- The session token must never be passed to the renderer.
- Provider credentials must never cross the IPC preload bridge to the renderer.

Reference: `docs/sovereign/engineering/ARCHITECTURE_CONVENTIONS.md`

---

## 8. Logging Redaction

**Secrets must never appear in log output.**

Rules:
- Never log a credential value at any log level.
- Never log an environment variable value that may contain a secret.
- Log credential presence with a safe indicator: `provider_key_configured: true`.
- Redact secrets from structured log fields before writing.
- Redact secrets from exception messages before logging.
- Ensure log rotation and log file permissions limit access to the owning user.

---

## 9. Diagnostics Redaction

When diagnostics are exported:
- Credential values must be replaced with `[REDACTED]` in all export formats.
- The presence of a configured credential may be reported as `configured: true`.
- Diagnostics must not contain environment variable values for sensitive variables.

---

## 10. Crash Report Redaction

If a crash reporting mechanism is implemented in a future phase:
- Crash reports must be scanned for secret patterns before transmission.
- Patterns resembling API keys, tokens, and passwords must be redacted.
- Crash reports must not be sent without explicit user consent.

---

## 11. Secret Rotation

When credential rotation is supported:
- The application must accept new credentials without requiring a restart where practical.
- Rotation must not interrupt in-flight requests where possible.
- Old credentials must be invalidated or deleted after successful rotation.
- Rotation events must be logged (credential name + rotation timestamp — never the value).

---

## 12. Secret Deletion

Memory deletion of secrets must be hard delete:
- Delete the credential from the OS credential manager.
- Overwrite in-memory copies where the language allows.
- Do not soft-delete (mark as deleted but retain the value).
- Confirm deletion is complete before reporting success to the user.

---

## 13. Provider Credentials

Provider API keys (OpenAI, Anthropic, Gemini, etc.) will be stored in the OS credential
manager when provider integrations are implemented (Phase 5+).

Rules for provider credentials:
- Each provider has one named credential entry.
- The credential is retrieved fresh for each request batch; not cached in process memory beyond the session.
- Provider SDK initialization must use the stored credential, not an environment variable in production.
- Provider credentials must never be exposed via IPC to the renderer.
- Provider names in the catalog: defined when providers are implemented. Not defined at Step 10.

---

## 14. Plugin Credentials

Third-party plugin credentials follow the same rules as provider credentials.
Plugin credential storage design is deferred to Phase 7 (tool runtime).

---

## 15. OAuth Tokens

OAuth access and refresh tokens are treated as secrets. Additional rules:
- Access tokens have short lifetimes; refresh tokens have long lifetimes and require stronger protection.
- OAuth flow must complete in the native browser, not in an Electron webview.
- The refresh token must never be passed to the renderer.
- Token refresh must happen in the backend or Electron main process.

---

## 16. Test Credentials

Automated tests must not use real credentials:
- Tests use test doubles that do not require real API keys.
- If a test requires a real credential (e.g., integration testing against a live provider),
  it must be explicitly marked, opt-in, and excluded from the default test run.
- CI must never store real provider credentials in repository secrets without explicit approval.

---

## 17. Secret Scanning

When CI is configured (Phase 2 Step 12+):
- A secret-scanning step must run on every pull request.
- Secret scanning must check for patterns resembling API keys, tokens, and passwords.
- Scan results must block merge if a secret is found.
- At Step 10, secret scanning is performed manually during code review.

---

## 18. Incident Response

If a secret is accidentally committed:
1. Immediately rotate the exposed credential with the provider.
2. Remove the secret from all branches using `git filter-repo` or equivalent.
3. Force-push the cleaned history to all remotes (requires explicit project-owner approval).
4. Notify affected services of the rotation.
5. Document the incident and preventive measures taken.

Do not assume that deleting a secret from the latest commit removes it from Git history.

---

## 19. Current Implementation Status

**No credential storage mechanism is implemented in Phase 2 Step 10.**

This document defines the policy. Implementation begins when provider integrations are
introduced in Phase 5 and when the secure storage foundation is built in Phase 4.
