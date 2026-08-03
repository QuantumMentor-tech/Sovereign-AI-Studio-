# Sovereign AI Studio Configuration

> **Status:** Phase 2 Step 10 — Configuration contracts defined
> **Runtime loader:** Not yet implemented (deferred to later phases)
> **Next Step:** Phase 2, Step 11: Dependency and Version Management Strategy

---

## 1. Purpose

This directory contains the authoritative configuration contracts, safe examples, versioned
profiles, JSON schemas, and environment-variable metadata for Sovereign AI Studio.

These files define **what configuration exists**, **what values are safe**, **what the schemas
require**, and **how configuration precedence works**. They do not implement runtime loading.

Runtime configuration loading will be implemented inside:
- The Sovereign desktop application (Phase 3+)
- The Electron main process (Phase 3+)
- The Python backend (Phase 4+)
- Test bootstrap code (Phase 4+)

---

## 2. Current Implementation Status

> **Step 10 defines configuration contracts, examples, schemas, and repository protections.
> It does not implement a runtime configuration loader.**

| Component | Status |
|---|---|
| Configuration profiles | ✅ Defined (development, test, production) |
| Environment templates | ✅ Created (`.env.example`, `.env.test.example`) |
| Environment-variable catalog | ✅ Created (`environment-variables.json`) |
| JSON schemas | ✅ Created (`schemas/`) |
| Local override example | ✅ Created (`local.example.json`) |
| Git ignore protection | ✅ Active |
| Runtime configuration loader | ❌ Not implemented |
| Desktop configuration loader | ❌ Not implemented |
| Backend configuration loader | ❌ Not implemented |
| Secret store | ❌ Not implemented |

---

## 3. Tracked Profiles

Profiles define safe defaults for each supported environment. They are tracked in Git
and must never contain secrets, personal paths, or machine-specific values.

| Profile | File | Purpose |
|---|---|---|
| Development | [`profiles/development.json`](profiles/development.json) | Local engineering and manual testing |
| Test | [`profiles/test.json`](profiles/test.json) | Automated test runs with isolation |
| Production | [`profiles/production.json`](profiles/production.json) | Packaged application safe defaults |

All profiles use:
- `local_only: true`
- `network_enabled: false`
- `telemetry_enabled: false`
- `backend_host: "127.0.0.1"` (loopback only)
- `backend_port: 0` (ephemeral)
- `auto_download_models: false`
- `auto_apply_migrations: false`
- `unsigned_plugins_allowed: false`

---

## 4. Schemas

JSON schemas define the valid structure for tracked configuration files.

| Schema | File | Validates |
|---|---|---|
| Runtime config | [`schemas/runtime-config.schema.json`](schemas/runtime-config.schema.json) | Tracked profiles |
| Environment catalog | [`schemas/environment-variable-catalog.schema.json`](schemas/environment-variable-catalog.schema.json) | `environment-variables.json` |

Schemas enforce:
- Required top-level keys
- No unknown properties (`additionalProperties: false`)
- Safe value constraints (no public binding, no sensitive logging)
- Enum validation for log levels and formats

---

## 5. Environment-Variable Catalog

[`environment-variables.json`](environment-variables.json) — Machine-readable catalog of all
`SOVEREIGN_*` environment variables.

Every entry includes:
- Variable name (unique, `SOVEREIGN_` prefix)
- Type (boolean, string, integer, path, enum)
- Description
- Default value
- Allowed values
- Whether it is secret (always `false` in this catalog)
- Whether it is security-critical
- Whether it is implemented at runtime (always `false` at Step 10)

---

## 6. Local Overrides

[`local.example.json`](local.example.json) — A safe example showing the structure of
a machine-local configuration override.

The real local override file — `config/local.json` — is **ignored by Git** and must
never be committed. It may contain non-secret, machine-specific values such as local
data directory paths or a developer log level.

**Do not create `config/local.json` manually.** Future bootstrap documentation
(Phase 2 Step 12) will explain when and how to create it.

Local override rules:
- May contain non-secret path choices, developer log level, test temp root
- Must NOT contain API keys, OAuth tokens, passwords, or credentials
- Must NOT contain personal absolute paths in tracked form
- Must NOT be committed to Git

---

## 7. Secret Prohibition

**No file in this directory may contain secrets.**

This means:
- No API keys
- No OAuth tokens
- No passwords
- No private certificates
- No user-specific credentials
- No provider credentials

Secrets belong in the OS credential manager at runtime. See:
[`docs/sovereign/engineering/SECRETS_AND_CREDENTIALS_POLICY.md`](../docs/sovereign/engineering/SECRETS_AND_CREDENTIALS_POLICY.md)

---

## 8. Configuration Precedence

From lowest to highest priority (higher overrides lower):

1. Built-in immutable defaults
2. Tracked environment profile (`config/profiles/<env>.json`)
3. Machine-local configuration override (`config/local.json` — ignored by Git)
4. Environment variables (`SOVEREIGN_*`)
5. Approved command-line flags
6. Ephemeral session overrides

**Security invariants cannot be weakened by any override source.**

See: [`docs/sovereign/engineering/CONFIGURATION_PRECEDENCE_AND_OVERRIDES.md`](../docs/sovereign/engineering/CONFIGURATION_PRECEDENCE_AND_OVERRIDES.md)

---

## 9. Cross-Platform Paths

Path variables (`SOVEREIGN_DATA_DIR`, `SOVEREIGN_CACHE_DIR`, etc.) must:

- Support Windows, macOS, and Linux
- Be resolved using approved runtime path utilities
- Use platform conventions (the runtime handles separators)
- Never contain embedded null characters
- Never perform path traversal
- Not appear as personal absolute paths in tracked files

Default platform-specific paths will be determined by the runtime loader in later phases.

---

## 10. Validation

When runtime loading is implemented, validation must:

- Run before starting dependent services
- Aggregate non-fatal errors where safe
- Never continue with dangerous defaults after an invalid explicit value
- Never print secret values in error messages
- Include the configuration source, property name, and safe remediation hint

See: [`docs/sovereign/engineering/CONFIGURATION_VALIDATION_AND_ERROR_POLICY.md`](../docs/sovereign/engineering/CONFIGURATION_VALIDATION_AND_ERROR_POLICY.md)

---

## 11. Future Runtime Loaders

When implemented, runtime configuration loaders must:

- Read the tracked profile for the active environment
- Apply the machine-local override where present
- Apply environment variables using `SOVEREIGN_` prefix
- Apply approved CLI flags
- Validate the merged configuration before use
- Never expose secret values in error messages or logs

No runtime loader exists in Step 10.

---

## 12. Files That Must Not Be Committed

| Pattern | Reason |
|---|---|
| `.env` | May contain secrets |
| `.env.local` | Machine-local — may contain secrets |
| `.env.development` | Machine-local |
| `.env.production` | Machine-local |
| `.env.test` | Machine-local |
| `.env.*.local` | Machine-local |
| `config/local.json` | Machine-local override |
| `config/*.local.json` | Machine-local overrides |
| `config/overrides/` | Machine-local directory |
| `.sovereign/` | Runtime state directory |

These patterns are enforced by `.gitignore`.

---

## 13. Current Step

**Phase 2, Step 10: Configuration and Environment Management** — Complete

## 14. Next Step

**Phase 2, Step 11: Dependency and Version Management Strategy** — Not started
