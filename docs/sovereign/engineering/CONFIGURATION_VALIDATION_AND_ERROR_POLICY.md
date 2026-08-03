# Configuration Validation and Error Policy

> **Status:** Defined — Phase 2 Step 10
> **Runtime enforcement:** Not implemented (deferred to Phase 3+ and Phase 4+)

---

## 1. Purpose

This document defines how configuration validation works, what errors are reported,
how error messages are formatted, and what behavior is required when invalid configuration
is detected.

---

## 2. Error Categories

| Code Name | Condition | Severity |
|---|---|---|
| `CFG_MISSING_CONFIGURATION` | Required configuration file is absent | Fatal |
| `CFG_INVALID_ENVIRONMENT` | `SOVEREIGN_ENV` value is not a supported environment name | Fatal |
| `CFG_INVALID_BOOLEAN` | Boolean variable value is not one of the accepted tokens | Fatal |
| `CFG_INVALID_INTEGER` | Integer variable value cannot be parsed as base-10 integer | Fatal |
| `CFG_INVALID_PORT` | Port value is outside `[0, 65535]` | Fatal |
| `CFG_INVALID_HOST` | Host value is not a valid IP address or hostname | Fatal |
| `CFG_INVALID_PATH` | Path value contains null characters or unsafe patterns | Fatal |
| `CFG_UNKNOWN_KEY` | Unrecognized configuration key encountered | Warning |
| `CFG_SCHEMA_VERSION_MISMATCH` | Profile `schema_version` does not match expected version | Fatal |
| `CFG_FORBIDDEN_OVERRIDE` | A lower-precedence source attempts to weaken a security invariant | Fatal |
| `CFG_SECRET_IN_CONFIG` | A secret-like value appears in non-secret configuration | Fatal |
| `CFG_PROFILE_MISMATCH` | Profile name field does not match expected profile for environment | Warning |
| `CFG_UNSAFE_PRODUCTION_VALUE` | A development-only setting is active in production | Fatal |
| `CFG_FILE_READ_FAILURE` | Configuration file cannot be read (permissions, encoding) | Fatal |
| `CFG_JSON_PARSE_FAILURE` | Configuration file is not valid JSON | Fatal |

---

## 3. Validation Rules

### 3.1 Validate Before Starting Services

Configuration must be fully validated and merged before starting:
- The Python backend
- The Electron main process lifecycle
- Any agent or tool worker
- Any database connection

A partially validated configuration must not reach service startup.

### 3.2 Aggregate Safe Errors

Non-fatal validation issues (warnings) may be aggregated and reported together.
Fatal errors should be reported immediately and startup aborted.

### 3.3 No Silent Fallback After Explicit Invalid Value

When a user explicitly sets a variable to an invalid value, the runtime loader must not
silently apply the default. The error must be reported and startup must fail.

**Correct behavior:**
```
SOVEREIGN_LOG_LEVEL=VERBOSE
Error: CFG_INVALID_ENUM — SOVEREIGN_LOG_LEVEL: value 'VERBOSE' is not allowed.
       Accepted values: DEBUG, INFO, WARNING, ERROR, CRITICAL
       Source: environment variable
Startup aborted.
```

**Incorrect behavior:**
```
SOVEREIGN_LOG_LEVEL=VERBOSE
(silently applies INFO default)
```

### 3.4 Never Print Secret Values

Error messages must never include the actual value of a secret or sensitive variable.
Report: variable name, source, issue, remediation. Never report: the value itself.

**Correct:**
```
Error: CFG_SECRET_IN_CONFIG — A value in config/profiles/development.json at key
       'provider_key' resembles a secret. Secrets are not permitted in tracked profiles.
```

**Incorrect:**
```
Error: provider_key='sk-abc123...' is not valid in a tracked profile.
```

### 3.5 Include Configuration Source

Every error message must identify the configuration source:
- `built-in default`
- `profile: config/profiles/development.json`
- `local override: config/local.json`
- `environment variable: SOVEREIGN_LOG_LEVEL`
- `CLI flag: --log-level`

### 3.6 Preserve Internal Parse Errors

Original parse errors (e.g., `json.JSONDecodeError` details) must be logged internally
at DEBUG level. User-visible messages must be clean and safe.

---

## 4. User-Safe Error Messages

User-visible error messages must:
- State what is wrong in plain language
- Identify the configuration source (file path or variable name)
- Identify the property name
- State accepted values or expected type
- Provide a remediation hint
- Never include secret values

Example format:
```
Configuration error [CFG_INVALID_BOOLEAN]:
  Source:     environment variable SOVEREIGN_LOCAL_ONLY
  Value:      "maybe" (invalid boolean)
  Accepted:   true, false, 1, 0, yes, no, on, off
  Remediation: Set SOVEREIGN_LOCAL_ONLY=true or SOVEREIGN_LOCAL_ONLY=false
```

---

## 5. Proposed Error Codes

Error codes are defined here for documentation and future implementation consistency.
They are not implemented in Step 10.

| Code | Numeric Proposal | Notes |
|---|---|---|
| `CFG_MISSING_CONFIGURATION` | 1001 | Reserved |
| `CFG_INVALID_ENVIRONMENT` | 1002 | Reserved |
| `CFG_INVALID_BOOLEAN` | 1003 | Reserved |
| `CFG_INVALID_INTEGER` | 1004 | Reserved |
| `CFG_INVALID_PORT` | 1005 | Reserved |
| `CFG_INVALID_HOST` | 1006 | Reserved |
| `CFG_INVALID_PATH` | 1007 | Reserved |
| `CFG_UNKNOWN_KEY` | 1008 | Reserved |
| `CFG_SCHEMA_VERSION_MISMATCH` | 1009 | Reserved |
| `CFG_FORBIDDEN_OVERRIDE` | 1010 | Reserved |
| `CFG_SECRET_IN_CONFIG` | 1011 | Reserved |
| `CFG_PROFILE_MISMATCH` | 1012 | Reserved |
| `CFG_UNSAFE_PRODUCTION_VALUE` | 1013 | Reserved |
| `CFG_FILE_READ_FAILURE` | 1014 | Reserved |
| `CFG_JSON_PARSE_FAILURE` | 1015 | Reserved |

Numeric assignments are tentative. Final values are confirmed when the runtime loader is implemented.

---

## 6. Startup Validation Sequence

When the runtime loader is implemented, the validation sequence must be:

1. Detect active environment (`SOVEREIGN_ENV`)
2. Load and parse the profile JSON — report `CFG_JSON_PARSE_FAILURE` if invalid
3. Check `schema_version` — report `CFG_SCHEMA_VERSION_MISMATCH` if wrong
4. Load and parse `config/local.json` if present — report `CFG_JSON_PARSE_FAILURE` if malformed
5. Apply environment variables — validate each variable type
6. Apply CLI flags — validate each flag value
7. Enforce security invariants — report `CFG_FORBIDDEN_OVERRIDE` if violated
8. Check for secret-like values in non-secret fields — report `CFG_SECRET_IN_CONFIG`
9. Validate final merged configuration against schema
10. Report all warnings; abort on any fatal error
11. Return typed, validated configuration object

---

## 7. Unknown Key Handling

When an unknown configuration key is encountered:
- Log a warning: `CFG_UNKNOWN_KEY — key '<name>' is not recognized in the configuration schema`
- Include source (file path, environment variable, or CLI flag)
- Do not apply the unknown key
- Do not abort startup for warnings in development and test
- Abort startup for unknown keys in production (stricter enforcement)

---

## 8. Security Invariant Violations

When a security invariant violation is detected:
- Report `CFG_FORBIDDEN_OVERRIDE` with the invariant name, attempted value, and enforced value
- Abort startup — do not continue with the invariant weakened
- Never silently apply the dangerous value

---

## 9. Configuration Diagnostic

A diagnostic command (future, Phase 4+) must be able to display:
- Active environment
- Active profile and path
- Presence of local override (yes/no, path)
- Active environment variables (names only, not values for sensitive fields)
- Final merged configuration (sensitive values redacted)
- All warnings encountered during loading
- All errors encountered during loading

---

## 10. Current Implementation Status

**No runtime validation is implemented at Step 10.**

This document defines the policy. Validation will be implemented in the runtime loaders
during Phase 3 (desktop) and Phase 4 (backend).
