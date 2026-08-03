# Configuration Profiles

> **Status:** Phase 2 Step 10 — Profiles defined; no runtime loader yet

---

## Purpose

This directory contains the tracked, versioned configuration profiles for Sovereign AI Studio.
Each profile defines safe default values for a specific environment.

---

## Profiles

| Profile | File | Environment | Purpose |
|---|---|---|---|
| Development | [`development.json`](development.json) | `development` | Local engineering, debugging, manual verification |
| Test | [`test.json`](test.json) | `test` | Automated tests with isolation and test doubles |
| Production | [`production.json`](production.json) | `production` | Packaged application safe defaults |

---

## Safe Defaults (All Profiles)

All profiles share these security-preserving defaults:

| Setting | Value | Reason |
|---|---|---|
| `local_only` | `true` | Privacy — no external transfers by default |
| `network_enabled` | `false` | Privacy — explicit user opt-in required |
| `telemetry_enabled` | `false` | Privacy — no silent data collection |
| `backend.host` | `"127.0.0.1"` | Security — loopback only |
| `backend.port` | `0` | Security — ephemeral, OS-assigned |
| `backend.public_binding_allowed` | `false` | Security invariant |
| `logging.include_sensitive_content` | `false` | Privacy — no secrets in logs |
| `features.auto_download_models` | `false` | Safety — requires user approval |
| `features.auto_apply_migrations` | `false` | Safety — requires user approval |
| `features.unsigned_plugins_allowed` | `false` | Security — verified plugins only |

---

## Profile Differences

| Setting | Development | Test | Production |
|---|---|---|---|
| `logging.level` | `DEBUG` | `WARNING` | `INFO` |
| `testing.use_test_doubles` | `false` | `true` | `false` |
| `testing.isolated_temp_storage` | `false` | `true` | `false` |
| `logging.debug_tracebacks` | `false` | `false` | `false` |

---

## Rules for Profiles

1. Profiles are tracked in Git and must never contain secrets.
2. Profiles must never contain personal absolute paths.
3. Path values must be `null` (resolved at runtime by platform logic).
4. All profiles must use the same top-level structure.
5. Profiles do not inherit from each other (no profile inheritance at Step 10).
6. Machine-local overrides (`config/local.json`) are applied after the profile by the runtime loader.
7. All profiles reject unknown top-level keys (enforced by schema).

---

## Future Loader Ownership

A future runtime configuration loader (Phase 3+ for desktop, Phase 4+ for backend) will:

1. Detect the active environment (`SOVEREIGN_ENV`).
2. Load the corresponding profile from this directory.
3. Apply the machine-local override (`config/local.json`) if present.
4. Apply environment variables (`SOVEREIGN_*`).
5. Apply approved CLI flags.
6. Validate the merged result against the schema.
7. Return a typed, validated configuration object.

No loader exists in Step 10.

---

## No Profile Inheritance

Profile inheritance (e.g., test extending development) is not implemented at Step 10.
Each profile is self-contained. If inheritance is needed in a future step, it must be
explicitly designed and approved.
