# Configuration and Environment Management

> **Status:** Defined — Phase 2 Step 10
> **Runtime loader:** Not implemented (deferred to Phase 3+ for desktop, Phase 4+ for backend)
> **Applies to:** All future Sovereign AI Studio applications, services, tests, and tooling

---

## 1. Purpose

This document defines the configuration and environment management strategy for Sovereign AI Studio.
It covers configuration domains, supported environments, profiles, environment variables, local
overrides, secrets, cross-platform paths, validation, and ownership.

---

## 2. Configuration Domains

Configuration is divided into six separate domains to prevent mixing of concerns:

| Domain | Description | Tracked in Git | Contains Secrets |
|---|---|---|---|
| **Repository configuration** | Profiles, schemas, examples, catalog | ✅ Yes | ❌ No |
| **Application runtime configuration** | Runtime settings controlling behavior | ✅ Profile defaults | ❌ No |
| **User preferences** | Theme, font, preferred model, UI behavior | ❌ No | ❌ No |
| **Workspace configuration** | Project-specific tools, agents, permissions | ❌ No | ❌ No |
| **Secrets** | Provider keys, OAuth tokens, credentials | ❌ No | ✅ Yes |
| **Ephemeral session overrides** | Temporary per-process settings | ❌ No | ❌ No |

---

## 3. Supported Environments

| Name | Purpose | Key Characteristic |
|---|---|---|
| `development` | Local engineering, debugging, manual testing | Debug logging allowed; test doubles off |
| `test` | Automated tests | Test doubles on; isolated temp storage; WARNING log level |
| `production` | Packaged application | Info logging; debug tracebacks off; no test doubles |

All environments share:
- `local_only: true`
- `network_enabled: false`
- `telemetry_enabled: false`
- Loopback backend binding
- No automatic model downloads
- No automatic destructive migrations
- No unsigned plugins

---

## 4. Tracked Profiles

Profiles live in `config/profiles/`. They define safe default values for each environment.

Rules:
- Must never contain secrets.
- Must never contain personal absolute paths (use `null` for all path values).
- Must use the same top-level structure (enforced by schema).
- Must pass `runtime-config.schema.json` validation.
- Changes to security-critical defaults require project-owner approval.

---

## 5. Environment Variables

All Sovereign-owned environment variables use the `SOVEREIGN_` prefix. The complete catalog
is at: `config/environment-variables.json`

| Category | Variables |
|---|---|
| Environment selection | `SOVEREIGN_ENV`, `SOVEREIGN_CONFIG_PROFILE`, `SOVEREIGN_CONFIG_LOCAL_PATH` |
| Privacy and network | `SOVEREIGN_LOCAL_ONLY`, `SOVEREIGN_NETWORK_ENABLED`, `SOVEREIGN_TELEMETRY_ENABLED` |
| Backend | `SOVEREIGN_BACKEND_HOST`, `SOVEREIGN_BACKEND_PORT` |
| Logging | `SOVEREIGN_LOG_LEVEL`, `SOVEREIGN_LOG_FORMAT`, `SOVEREIGN_DEBUG_TRACEBACKS` |
| Runtime paths | `SOVEREIGN_DATA_DIR`, `SOVEREIGN_CACHE_DIR`, `SOVEREIGN_LOG_DIR`, `SOVEREIGN_TEMP_DIR` |
| Safety controls | `SOVEREIGN_AUTO_DOWNLOAD_MODELS`, `SOVEREIGN_AUTO_APPLY_MIGRATIONS`, `SOVEREIGN_ALLOW_UNSIGNED_PLUGINS` |
| Testing | `SOVEREIGN_USE_TEST_DOUBLES`, `SOVEREIGN_TEST_TEMP_ROOT` |

Provider SDK variables are not owned by Sovereign and will be documented separately
when provider integrations are implemented.

**Boolean variable rules:**
- Accept only: `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off` (case-insensitive)
- Reject ambiguous values
- Normalize to `true` or `false`

**Integer variable rules:**
- Parse base-10 only
- Reject decimals and negative values unless the variable explicitly permits them
- Validate against the allowed range

**Enum variable rules:**
- Reject unknown values
- Do not silently fall back to a default when an explicit invalid value is provided

---

## 6. Machine-Local Overrides

A machine-local configuration override allows per-machine non-secret customization
without changing tracked profiles.

| File | Status | Purpose |
|---|---|---|
| `config/local.example.json` | Tracked — safe example | Documents the override structure |
| `config/local.json` | **Ignored by Git** | Real machine-local override (not committed) |

Allowed in local overrides:
- Local data directory path
- Local cache directory path
- Developer log level
- Test temporary root

Forbidden in local overrides:
- API keys, tokens, passwords
- Private certificates
- User conversation data
- Model or checkpoint contents
- Machine-local paths in tracked files

---

## 7. User Preferences

User preferences (theme, font size, preferred model, accessibility settings) are stored by
the application at runtime in the user-data directory. They are not tracked in the repository.
They must not contain secrets.

---

## 8. Workspace Configuration

Workspace settings (approved directories, tool permissions, knowledge collections) are stored
per-project in the workspace data directory. They are not tracked in the repository.
They must not contain secrets.

---

## 9. Secrets

Secrets are provider API keys, OAuth tokens, plugin credentials, and service tokens.

**Secrets must not be stored in:**
- Tracked JSON profiles
- `.env.example` or `.env.test.example`
- Root README or engineering documentation
- Test fixtures or screenshots
- Diagnostics exports or logs
- Completion reports or review reports
- Git history

**Future secret storage (not yet implemented):**
- Windows: Windows Credential Manager
- macOS: Keychain
- Linux: Secret Service-compatible storage
- Encrypted local fallback: designed in a later phase

**Development injection (future):**
Secrets may be injected through the process environment, an ignored `.env` file, or OS
credential store. Full instructions will be in the Phase 2 Step 12 bootstrap documentation.

See: `docs/sovereign/engineering/SECRETS_AND_CREDENTIALS_POLICY.md`

---

## 10. Ephemeral Session Overrides

Temporary per-process configuration (e.g., `--port 8080` as a CLI flag) forms ephemeral
session overrides. They apply only for the current process and are not persisted unless
the user explicitly saves them.

---

## 11. Safe Defaults

| Setting | Default | Reason |
|---|---|---|
| `local_only` | `true` | Privacy — no external transfers without user consent |
| `network_enabled` | `false` | Privacy — explicit opt-in required |
| `telemetry_enabled` | `false` | Privacy — no silent data collection |
| `backend_host` | `127.0.0.1` | Security — loopback only |
| `backend_port` | `0` (ephemeral) | Security — no predictable fixed port |
| `log_level` | `INFO` (production) | Balance of visibility and performance |
| `log_format` | `json` | Structured logs for future tooling |
| `debug_tracebacks` | `false` | Security — no internal details in user errors |
| `auto_download_models` | `false` | Safety — requires user approval |
| `auto_apply_migrations` | `false` | Safety — requires user approval |
| `unsigned_plugins_allowed` | `false` | Security — verified plugins only |

---

## 12. Cross-Platform Path Behavior

Runtime path variables (`SOVEREIGN_DATA_DIR`, etc.) must:

- Support Windows, macOS, and Linux
- Be resolved using platform-specific runtime path utilities (not hardcoded separators)
- Be normalized and validated before use
- Reject embedded null characters
- Not perform path traversal
- Default to platform-standard application directories when `null`

Windows default examples (illustrative — not implemented):
- Data: `%APPDATA%\SovereignAIStudio\`
- Cache: `%LOCALAPPDATA%\SovereignAIStudio\Cache\`

macOS/Linux defaults will follow `XDG_DATA_HOME` and `XDG_CACHE_HOME` conventions.

---

## 13. Future Desktop Loading (Phase 3+)

The Electron main process will load configuration by:
1. Reading `SOVEREIGN_ENV` (or defaulting to `production` for packaged builds)
2. Loading the corresponding profile from `config/profiles/`
3. Applying `config/local.json` if present
4. Applying environment variables
5. Validating the merged result
6. Passing a typed, validated configuration object to dependent services

---

## 14. Future Backend Loading (Phase 4+)

The Python backend will load configuration similarly, consuming the typed configuration
object passed by Electron main or reading it independently for CLI contexts.

---

## 15. Future Test Loading (Phase 4+)

Test infrastructure will load the `test` profile, enable test doubles, and use an isolated
temporary storage root for each test session.

---

## 16. Logging Configuration

Log output must:
- Use structured JSON format by default
- Include timestamp, severity, component, and correlation ID
- Never include secrets or sensitive user content
- Write to a configurable log directory
- Respect the configured log level

---

## 17. Feature Configuration

Features not yet implemented default to disabled:
- `external_providers_enabled: false`
- `plugins_enabled: false`
- `mcp_enabled: false`

These will be enabled by user configuration after implementation in later phases.

---

## 18. Network Configuration

Network access is disabled by default (`network_enabled: false`). External calls — provider
requests, model downloads, external transfers — are blocked until the user explicitly enables
network access through the application's provider or network settings panel.

---

## 19. Local-Only Enforcement

`local_only: true` is a security invariant. When enabled:
- All provider calls are blocked
- All model download requests are blocked
- All external transfers are blocked
- The backend accepts connections only from loopback

This must be enforced architecturally in the backend (not just at the UI layer).

---

## 20. Current Implementation Status

| Item | Status |
|---|---|
| Configuration contracts defined | ✅ Step 10 |
| Environment templates created | ✅ Step 10 |
| Tracked profiles created | ✅ Step 10 |
| Schemas created | ✅ Step 10 |
| Variable catalog created | ✅ Step 10 |
| Git ignore protection active | ✅ Step 10 |
| Runtime configuration loader | ❌ Not implemented |
| Desktop configuration loader | ❌ Not implemented |
| Backend configuration loader | ❌ Not implemented |
| Secret store | ❌ Not implemented |
| Bootstrap documentation | ❌ Not yet (Phase 2 Step 12) |

---

## 21. Ownership

| Component | Owner Phase | Owner Step |
|---|---|---|
| Configuration contracts and schemas | Phase 2 | Step 10 |
| Desktop configuration loader | Phase 3 | Step 15 |
| Backend configuration loader | Phase 4 | Step 22 |
| Secret store | Phase 4 | Step 22 |
| Test configuration bootstrap | Phase 4 | Step 22 |
| Configuration validation enforcement | Phase 3–4 | With loaders |

---

## 22. Future Work

- Implement runtime configuration loaders in Phase 3 (desktop) and Phase 4 (backend)
- Implement OS credential manager integration in Phase 4
- Define platform-specific default paths in Phase 3
- Write bootstrap documentation in Phase 2 Step 12
- Add CI validation of profiles against schemas when CI is configured
- Design encrypted local fallback for environments without a credential manager
