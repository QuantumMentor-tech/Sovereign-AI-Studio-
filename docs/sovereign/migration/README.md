# Sovereign AI Studio Migration Documentation

> **Directory type:** Migration roadmap and compatibility contract
> **Status:** Phase 1 Step 6 — Migration plan complete
> **Migration status:** Plan defined — migration has not started

---

## 1. Purpose

This directory contains the authoritative migration plan for transforming ForgeMind Studio
into the Sovereign AI Studio platform. The plan is incremental, adapter-first, test-driven,
and fully reversible.

No migration has been performed yet. All documents in this directory are planning documents
only. The first migration work begins in Phase 2, Step 7.

---

## 2. Core Principle

ForgeMind Studio is preserved, wrapped, adapted, tested, and integrated — never replaced
through a destructive rewrite. The CLI, configuration schemas, tokenizer formats, shard
formats, checkpoint schemas, and model architecture remain intact until verified replacements
exist, pass compatibility tests, and are explicitly approved.

---

## 3. Migration Documents

| Document | Contents |
|---|---|
| [`MASTER_MIGRATION_ROADMAP.md`](MASTER_MIGRATION_ROADMAP.md) | Executive overview, waves, phase ownership, gates |
| [`MIGRATION_PRINCIPLES.md`](MIGRATION_PRINCIPLES.md) | Mandatory principles and forbidden behaviors |
| [`LEGACY_TO_TARGET_COMPONENT_MAP.md`](LEGACY_TO_TARGET_COMPONENT_MAP.md) | Every legacy subsystem mapped to future target |
| [`COMPATIBILITY_CONTRACT.md`](COMPATIBILITY_CONTRACT.md) | Compatibility classes C0–C6 and guarantees |
| [`CLI_AND_API_COMPATIBILITY.md`](CLI_AND_API_COMPATIBILITY.md) | CLI commands, exit codes, Python symbols |
| [`DATA_TOKENIZER_SHARD_AND_CHECKPOINT_MIGRATION.md`](DATA_TOKENIZER_SHARD_AND_CHECKPOINT_MIGRATION.md) | Artifact immutability, conversion rules, validation |
| [`CONFIGURATION_AND_SCHEMA_MIGRATION.md`](CONFIGURATION_AND_SCHEMA_MIGRATION.md) | Schema versioning, defaults, unknown-field handling |
| [`ADAPTER_AND_COEXISTENCE_STRATEGY.md`](ADAPTER_AND_COEXISTENCE_STRATEGY.md) | Legacy, adapter, and native Sovereign modes |
| [`MIGRATION_WAVES_AND_GATES.md`](MIGRATION_WAVES_AND_GATES.md) | All 16 waves and six gate types |
| [`DUAL_RUN_SHADOW_AND_CUTOVER_STRATEGY.md`](DUAL_RUN_SHADOW_AND_CUTOVER_STRATEGY.md) | Comparison categories and cutover rules |
| [`ROLLBACK_AND_DISASTER_RECOVERY.md`](ROLLBACK_AND_DISASTER_RECOVERY.md) | Rollback triggers and non-destructive recovery |
| [`MIGRATION_TEST_STRATEGY.md`](MIGRATION_TEST_STRATEGY.md) | Test layers mapped to migration waves |
| [`DEPRECATION_AND_REMOVAL_POLICY.md`](DEPRECATION_AND_REMOVAL_POLICY.md) | Approval requirements for deprecation and removal |
| [`MIGRATION_RISK_REGISTER.md`](MIGRATION_RISK_REGISTER.md) | 28 migration-specific risks |
| [`MIGRATION_REQUIREMENTS_MAPPING.md`](MIGRATION_REQUIREMENTS_MAPPING.md) | P0 requirements mapped to waves and evidence |
| [`MIGRATION_MANIFEST.json`](MIGRATION_MANIFEST.json) | Machine-readable migration manifest |

---

## 4. Migration ADRs

| ADR | Decision |
|---|---|
| [`adr/ADR-MIG-001-INCREMENTAL-MIGRATION.md`](adr/ADR-MIG-001-INCREMENTAL-MIGRATION.md) | Incremental wave-by-wave migration strategy |
| [`adr/ADR-MIG-002-ADAPTER-FIRST-INTEGRATION.md`](adr/ADR-MIG-002-ADAPTER-FIRST-INTEGRATION.md) | Adapter-first before any rewrite |
| [`adr/ADR-MIG-003-DUAL-RUN-VALIDATION.md`](adr/ADR-MIG-003-DUAL-RUN-VALIDATION.md) | Dual-run before cutover |
| [`adr/ADR-MIG-004-COMPATIBILITY-VERSIONING.md`](adr/ADR-MIG-004-COMPATIBILITY-VERSIONING.md) | Separate versioning per subsystem |
| [`adr/ADR-MIG-005-ROLLBACK-PRESERVATION.md`](adr/ADR-MIG-005-ROLLBACK-PRESERVATION.md) | Rollback required for every wave |
| [`adr/ADR-MIG-006-LEGACY-CLI-COEXISTENCE.md`](adr/ADR-MIG-006-LEGACY-CLI-COEXISTENCE.md) | ForgeMind CLI remains usable during migration |
| [`adr/ADR-MIG-007-ARTIFACT-IMMUTABILITY.md`](adr/ADR-MIG-007-ARTIFACT-IMMUTABILITY.md) | Legacy artifacts are immutable during migration |
| [`adr/ADR-MIG-008-DATABASE-INTRODUCTION.md`](adr/ADR-MIG-008-DATABASE-INTRODUCTION.md) | Registration-first database introduction |

---

## 5. Current Status

| Milestone | Status |
|---|---|
| Phase 1 Step 1 — Audit | Complete |
| Phase 1 Step 2 — Baseline freeze | Complete |
| Phase 1 Step 3 — Vision | Complete |
| Phase 1 Step 4 — Product scope | Complete |
| Phase 1 Step 5 — Architecture blueprint | Complete |
| Phase 1 Step 6 — Migration roadmap | Complete |
| **Phase 1** | **Complete** |
| Phase 2 Step 7 — Monorepo structure | Not started |
| Sovereign application implementation | Not started |

---

## 6. Next Step

**Phase 2, Step 7: Sovereign AI Studio Monorepo Structure**

Step 7 will create the approved monorepo directory structure as defined in
`docs/sovereign/architecture/FUTURE_MONOREPO_BLUEPRINT.md`. No ForgeMind source code
will be moved until migration gates pass.
