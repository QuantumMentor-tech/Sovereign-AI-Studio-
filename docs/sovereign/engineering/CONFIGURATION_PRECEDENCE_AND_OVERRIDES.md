# Configuration Precedence and Overrides

> **Status:** Defined — Phase 2 Step 10
> **Runtime enforcement:** Not implemented (deferred to Phase 3+ and Phase 4+)

---

## 1. Purpose

This document defines how configuration values from multiple sources are merged, which sources
override which, and which values cannot be overridden under any circumstances.

---

## 2. Precedence Order

Configuration values are resolved using this order. Higher-numbered sources override lower-numbered
sources, except where security invariants apply.

| Priority | Source | Description |
|---|---|---|
| 1 (lowest) | Built-in immutable defaults | Hardcoded safe values in the runtime loader |
| 2 | Tracked environment profile | `config/profiles/<env>.json` |
| 3 | Machine-local configuration override | `config/local.json` (ignored by Git) |
| 4 | Environment variables | `SOVEREIGN_*` process environment |
| 5 | Approved command-line flags | Explicit per-invocation flags |
| 6 (highest) | Ephemeral session overrides | Temporary per-process settings |

A source at priority N overrides a source at priority N-1 **only when the value is eligible
for override** (see Section 3 — Security Invariants).

---

## 3. Security Invariants

Security invariants are values that must not be weakened through any ordinary configuration source.
The runtime loader must enforce these after merging all sources.

| Invariant | Constraint | Why |
|---|---|---|
| `local_only` | Cannot be set to `false` through env variables or overrides | Prevents silent external transfer |
| `backend.host` | Cannot be set to `0.0.0.0` or `::` | Prevents public backend exposure |
| `backend.public_binding_allowed` | Always `false` in tracked profiles | Security boundary |
| `logging.include_sensitive_content` | Always `false` | Prevents secret exposure in logs |
| `features.unsigned_plugins_allowed` | Always `false` | Prevents malicious plugin loading |
| High-risk approval gates | Cannot be disabled through configuration | Human oversight is mandatory |
| Renderer secret access | Cannot be enabled through configuration | Renderer is least-trusted process |

A lower-precedence source cannot restore a security invariant that an override appears to weaken.
The runtime loader must detect this condition and either reject the full configuration or apply
the safe value while logging a warning.

---

## 4. Profile Selection

The active profile is determined by:

1. `SOVEREIGN_ENV` environment variable (if set and valid)
2. `SOVEREIGN_CONFIG_PROFILE` environment variable (if set and valid; overrides `SOVEREIGN_ENV` profile selection)
3. Built-in default: `development`

Invalid profile names are rejected. No silent fallback to a different profile name.

---

## 5. Environment Overrides

Environment variables apply after the tracked profile and local override. Rules:

- Boolean values accept `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off` (case-insensitive)
- Unknown values for boolean fields are rejected (not silently ignored)
- Enum values must match the allowed list exactly (case-sensitive)
- Port values must be integers in range `[0, 65535]`
- Path values must not contain null characters
- Security-critical variable changes require approval (documented in catalog)

---

## 6. CLI Overrides

Approved command-line flags apply at priority 5. Only flags explicitly declared in the CLI
schema are permitted. Undocumented flags are rejected with a clear error message.

---

## 7. Session Overrides

Ephemeral session overrides (priority 6) are not persisted. They apply only to the current
process lifetime. Examples:

- Backend port assigned by the OS (ephemeral port 0)
- Per-test-session temporary directory
- Emergency debug toggle during support session

---

## 8. User Preferences

User preferences (theme, font, UI layout) form a separate configuration domain. They:
- Are stored by the application at runtime
- Override UI defaults but not security settings
- Must not override security invariants

---

## 9. Workspace Settings

Workspace settings (approved directories, tool permissions, agent settings) form a separate
configuration domain. They:
- Are project-specific
- Are applied after user preferences
- Must not contain secrets
- Must not override security invariants

---

## 10. Conflict Resolution

When two sources of the same priority provide conflicting values for the same key:
- Last-applied value wins (environment variables override local override of the same key)
- The conflict is logged at DEBUG level in development and WARNING in production
- Security-invariant conflicts are rejected with an error

---

## 11. Unknown Keys

Unknown configuration keys encountered during loading must be:
- Logged as a WARNING
- Not silently ignored
- Not applied to the merged configuration
- Reported in the configuration diagnostic output

Future versions may reject unknown keys with an error once the schema stabilizes.

---

## 12. Invalid Values

When an invalid explicit value is provided:
- The invalid value is rejected
- The runtime loader does NOT fall back to a default silently
- An error is reported with: source, key, actual value, expected type or enum, remediation hint
- Secret values are never echoed in error messages

---

## 13. Diagnostic Reporting

When runtime loading is implemented, a configuration diagnostic must be available that shows:
- Active environment and profile
- Active local override (path and whether it was found)
- Active environment variables (names only — not values for sensitive fields)
- Security invariants in effect
- Final merged values (with sensitive fields redacted)

---

## 14. Examples

### Example 1: Environment variable overrides log level

```
Profile (development.json): logging.level = DEBUG
Environment variable:        SOVEREIGN_LOG_LEVEL=WARNING
Result:                      logging.level = WARNING  (env var wins at priority 4)
```

### Example 2: CLI flag overrides backend port

```
Profile (development.json): backend.port = 0
CLI flag:                   --backend-port=8765
Result:                     backend.port = 8765  (CLI flag wins at priority 5)
```

### Example 3: Security invariant rejects public binding

```
Environment variable: SOVEREIGN_BACKEND_HOST=0.0.0.0
Runtime loader behavior: REJECT — public binding is a security invariant.
Error: "SOVEREIGN_BACKEND_HOST: public binding is not permitted. Value must be 127.0.0.1."
Result: backend.host remains 127.0.0.1 OR startup is aborted (loader decides based on severity)
```

### Example 4: Invalid Boolean rejection

```
Environment variable: SOVEREIGN_LOCAL_ONLY=maybe
Runtime loader behavior: REJECT — unknown boolean value.
Error: "SOVEREIGN_LOCAL_ONLY: invalid boolean value 'maybe'. Accepted: true/false/1/0/yes/no/on/off."
Result: startup aborted — no silent default applied
```

### Example 5: Unknown variable warning

```
Environment variable: SOVEREIGN_UNKNOWN_SETTING=foo
Runtime loader behavior: LOG WARNING.
Warning: "Unknown environment variable SOVEREIGN_UNKNOWN_SETTING. Check the environment variable catalog."
Result: variable is ignored — not applied to configuration
```

---

## 15. Forbidden Overrides

The following cannot be changed through any configuration source, environment variable,
CLI flag, or override:

- Renderer process gaining access to secrets
- Backend binding to a non-loopback address
- Disabling the local-only mode silently
- Enabling unsigned plugins in production
- Enabling sensitive content logging
- Bypassing high-risk approval gates
- Auto-applying destructive migrations without user approval
