# Configuration Schemas

> **Status:** Phase 2 Step 10 — Schemas defined; no automated runtime enforcement yet

---

## Purpose

This directory contains JSON Schema files that define the valid structure for Sovereign AI Studio
configuration. Schemas ensure tracked profiles, catalog files, and future configuration objects
conform to documented contracts.

---

## Schemas

| Schema | File | Validates |
|---|---|---|
| Runtime config profile | [`runtime-config.schema.json`](runtime-config.schema.json) | `config/profiles/*.json` |
| Environment variable catalog | [`environment-variable-catalog.schema.json`](environment-variable-catalog.schema.json) | `config/environment-variables.json` |

---

## Schema Versioning

- All schemas use `$schema: https://json-schema.org/draft/2020-12/schema`
- All schemas include a `$id` and descriptive `title`
- Schema changes that break backward compatibility require a version bump and migration documentation
- Schema version `1.0` governs all Step 10 configuration files

---

## Validation Expectations

Profiles and catalog files are validated:
- During implementation review (manual, using `python -m json.tool`)
- Against schemas using a future configured validator
- By CI checks when CI is configured in a later phase

At Step 10, no automated schema validation is wired into tests or CI.

---

## Breaking Schema Changes

A breaking schema change (e.g., adding a required field, removing an allowed value, renaming
a field) requires:

1. A version bump in `schema_version`
2. An Architecture Decision Record (ADR) documenting the change
3. Migration documentation explaining how existing profiles are updated
4. Project-owner approval

---

## Unknown Property Rejection

All schemas use `additionalProperties: false`. This means:
- Unknown top-level keys are rejected
- Unknown nested keys are rejected
- Profiles must conform exactly to the schema structure

When adding new configuration fields to a profile, update the schema first, then add the field.

---

## Runtime Loader Not Implemented

No runtime loader validates against these schemas at Step 10. When the runtime loader is
implemented (Phase 3+ for desktop, Phase 4+ for backend), it must:

- Load and validate against `runtime-config.schema.json`
- Report schema violations with the property name, actual value, and remediation hint
- Never continue with invalid configuration for security-critical fields
