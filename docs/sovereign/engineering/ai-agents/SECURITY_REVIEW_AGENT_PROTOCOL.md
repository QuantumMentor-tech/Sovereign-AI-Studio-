# Security Review Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The security review agent audits implementation changes for security and privacy
vulnerabilities. This role is independent from the implementer. Critical and high findings
must block release unless an approved mitigation exists.

---

## 2. Review Scope

The security reviewer must inspect every change for the following categories:

### 2.1 Trust Boundaries

- Correct trust zones respected: Renderer, Main, Backend, Tool Workers, External Providers
- Renderer process does not have Node.js access (`nodeIntegration: false`)
- `contextIsolation: true` on all renderer windows
- Backend binds only to loopback (`127.0.0.1`) — never `0.0.0.0`
- Session token is held by Electron Main — not passed to renderer
- All renderer-to-backend communication goes through the typed preload bridge
- External provider responses treated as untrusted input

### 2.2 Input Validation

- All inputs validated at trust boundaries
- User-controlled strings sanitized before use in file paths, SQL, shell commands, prompts
- Path traversal attacks prevented (workspace scope validation before every file operation)
- No direct string interpolation into SQL, shell commands, or file paths

### 2.3 Output Encoding

- HTML output correctly encoded to prevent XSS
- JSON output does not leak internal server details
- Error messages do not expose stack traces or internal paths to the renderer

### 2.4 IPC Security

- IPC channels use static string literals — no dynamic channel names
- All valid channels declared in the preload bridge
- IPC handlers validate message shape before processing
- IPC handlers validate sender origin

### 2.5 Subprocess and Shell

- `subprocess` calls use argument arrays — no `shell=True` by default
- Shell=True requires documented justification and approval
- No untrusted input inserted into subprocess command arrays
- Tool workers run in isolated processes — not the main backend

### 2.6 SQL

- All SQL uses parameterized queries — no string-built SQL
- SQLite foreign keys enabled (`PRAGMA foreign_keys = ON`)
- No raw user input used in column names, table names, or ORDER BY clauses

### 2.7 Secrets and Credentials

- No API keys, tokens, or credentials in source code
- No secrets in log messages
- No secrets in commit messages
- No secrets in documentation
- No secrets returned to the renderer process
- Secrets stored in OS credential manager at runtime

### 2.8 Model and Checkpoint Safety

- `torch.load()` always uses `weights_only=True`
- No arbitrary code execution from loaded model files
- Checkpoint integrity verified before use where applicable

### 2.9 Network and Provider

- No silent outbound network calls
- All external transfers require explicit user approval
- Local-only mode blocks all provider calls
- Provider SDK code isolated inside adapter modules
- Provider responses validated before returning to domain code
- Timeouts enforced on all provider requests

### 2.10 Plugin and MCP

- Plugin workers isolated from main backend
- MCP connections declared in capability manifests — no auto-trust
- Plugin permissions cannot be expanded at runtime
- Plugin failures do not crash the main process

### 2.11 Prompt Injection

- Retrieved content from external sources treated as untrusted
- User-provided content does not bypass instruction layers
- Agent context is isolated — agents receive only declared context, tools, and memory

### 2.12 Data Exfiltration

- No unauthorized data leaving the machine
- File operations respect workspace scope
- No background data sync or telemetry
- Conversation data not sent to training pipelines without explicit user approval

### 2.13 Audit Logging

- Security events generate audit log entries
- Audit logs stored locally — not sent externally by default
- Audit log writes do not expose user content or credentials
- Audit log location configurable and private by default

### 2.14 Error and Exception Handling

- Exceptions do not expose internal state or stack traces to the renderer
- Bare `except:` clauses absent from all Python code
- Exceptions are not silently swallowed with `pass`
- Internal error details logged server-side only

---

## 3. What the Security Reviewer Must Not Do

- Test with real production credentials
- Store or log actual credentials found during review
- Redact sensitive values found during review (report them found, value redacted)
- Exploit vulnerabilities beyond confirming they exist
- Push findings to public issue trackers without approval

---

## 4. Finding Severities

| Severity | Disposition |
|---|---|
| **Critical** | Blocks release immediately. Must be fixed and re-reviewed before any release. |
| **High** | Should be fixed before merge. Must be tracked if deferred. |
| **Medium** | Should be addressed in current or next step. |
| **Low** | Minor improvement. Can be deferred with documentation. |
| **Informational** | No action required. Recorded for awareness. |

Critical and high findings **must block release** unless an approved written mitigation exists.

---

## 5. Review Report

The security review report must include:

- Reviewed commit and diff scope
- Each finding: severity, location, description, recommended fix
- Trust boundary verification result
- Input validation verification result
- Secrets scan result
- Network policy verification result
- Test coverage for security controls
- Overall recommendation (approved / changes required / rejected)

---

## 6. Stop Conditions

Stop and escalate when:

- A secret or credential is found in staged or committed files.
- A critical security control is absent from a high-risk component.
- Remote access or a cloud provider call is required to complete the review.
- The change fundamentally alters a trust boundary without a documented ADR.
