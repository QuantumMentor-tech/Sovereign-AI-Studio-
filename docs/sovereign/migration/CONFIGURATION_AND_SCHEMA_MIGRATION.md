# Configuration and Schema Migration

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Current Configuration Files

| File | Schema | Purpose | Compat Class |
|---|---|---|---|
| `config/data_config.json` | Unversioned (v0.1.0 baseline) | Data pipeline | C0 until Sovereign config layer |
| `config/model_config.json` | Unversioned | Model architecture | C0 until model profile schema |
| `config/train_config.json` | Unversioned | Training hyperparameters | C0 until training job schema |
| `config/sample_config.json` | Unversioned | Inference settings | C0 until inference config schema |

---

## 2. Configuration Migration Rules

- Legacy JSON files remain readable as-is throughout migration
- New configuration schemas must include a `schema_version` field
- Unknown fields must not be discarded silently (preserve or report them)
- Migration must preserve the original file at its original path
- Converted configurations are written to a new approved location
- Conversion must generate a human-readable report
- Invalid values must block conversion with a clear error
- Defaults must not silently change behavior between legacy and Sovereign
- Relative paths must remain project-relative where feasible
- Secret values must not be moved into normal configuration files

---

## 3. Schema Versioning

Future Sovereign configuration schemas will use:

```json
{
  "schema_version": "1.0",
  "schema_name": "sovereign.data_config",
  ...
}
```

Version format:
- `MAJOR.MINOR.PATCH`
- Patch: compatible correction
- Minor: backward-compatible capability addition
- Major: controlled breaking change requiring migration utility

Legacy schemas without `schema_version` are treated as `"legacy-0.1.0"`.

---

## 4. Unknown-Field Policy

When a Sovereign service reads a legacy configuration file:
1. Known fields are used normally
2. Unknown fields are preserved in an `extra_fields` map
3. Unknown fields are logged at DEBUG level
4. Unknown fields do not cause an error
5. If the unknown field affects critical behavior, a WARNING is emitted

This prevents silent data loss when configuration evolves.

---

## 5. Future Configuration Layers

Sovereign will introduce additional configuration layers that do not overwrite the legacy JSON files:

| Layer | Format | Scope | Overrides |
|---|---|---|---|
| Platform configuration | JSON/TOML | Installation-level | None |
| User preferences | SQLite/JSON | User-level | Platform defaults |
| Workspace settings | SQLite | Per-project | User preferences |
| Agent settings | JSON manifest | Per-agent | — |
| Model profiles | JSON | Per-model | — |
| Provider settings | Encrypted store | Per-provider | — |
| Model Lab legacy configs | Existing JSON files | Per-run | Not overridden |

These layers are additive. They do not implicitly overwrite each other.
Sovereign reads legacy configs through the ForgeMind Config Adapter; legacy files are never
the output target of a Sovereign write operation during migration.

---

## 6. Required Migration Steps Per Config File

When a Sovereign service needs to use a legacy configuration:

**Phase 4 (Backend Foundation):**
- ForgeMind Config Adapter reads legacy JSON
- Translates to Sovereign-compatible internal config objects
- Preserves original file untouched
- Validates required fields
- Reports unknown fields

**Phase 5 (Storage Foundation):**
- Config files registered in artifact registry (metadata only)
- Schema version recorded as `"legacy-0.1.0"`

**Phase 15 (Model Lab Integration):**
- Training and inference jobs read configs through adapter
- New job configurations may be created in Sovereign schema
- Legacy config files still readable and usable independently

**Future (if schema migration required):**
- New schema created with `schema_version: "2.0"`
- Migration utility converts from legacy to new
- Original preserved
- Conversion report generated
- User approves before new schema becomes canonical

---

## 7. Environment Variables

Current ForgeMind relevant environment variables:

| Variable | Effect | Migration Rule |
|---|---|---|
| `PYTHONUTF8=1` | Enables UTF-8 for stdout (fixes Windows charmap issue) | Must be set in all Sovereign backend launch environments |
| `PYTHONIOENCODING=utf-8` | Alternative UTF-8 fix | Document as equivalent to `PYTHONUTF8=1` |
| `PYTHONDONTWRITEBYTECODE=1` | Suppresses bytecode cache | Used in test commands; preserve in CI |

Environment variable handling must be part of backend process startup in Phase 4.
