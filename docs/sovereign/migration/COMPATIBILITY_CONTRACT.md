# Compatibility Contract

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Compatibility Classes

| Class | Label | Meaning | When Allowed |
|---|---|---|---|
| C0 | Exact Compatibility | Behavior, format, command, or schema is unchanged | Always — default for any interface not explicitly migrated |
| C1 | Compatible Through Adapter | Existing format or behavior exposed via new adapter; legacy data unchanged | When a Sovereign wrapper adds capabilities without changing legacy behavior |
| C2 | Compatible With Versioned Translation | New system reads legacy format and translates in memory or approved reversible process | When translation is lossless, reversible, and validated by round-trip tests |
| C3 | Controlled Breaking Change | Breaking change allowed only with version increment, migration utility, backup, docs, tests, user approval, and rollback | Only when C0–C2 are technically impossible and project owner approves |
| C4 | Legacy Read-Only Support | New system can read or inspect the legacy format but does not create new artifacts in it | During phased migration when both old and new formats coexist |
| C5 | Deprecated | Supported temporarily with clear warnings and a published minimum-support period and removal plan | When a verified replacement exists and an adoption period has been announced |
| C6 | Removed | Legacy interface or format is permanently retired | Only after C5 support period ends, rollback period ends, and project owner explicitly approves |

---

## 2. Current Compatibility Assignments

### CLI Commands (detailed in `CLI_AND_API_COMPATIBILITY.md`)

All current ForgeMind CLI commands: **C0** until a Sovereign replacement passes Gate E.

### Configuration Schemas (detailed in `CONFIGURATION_AND_SCHEMA_MIGRATION.md`)

All four JSON config schemas: **C0** until new Sovereign schema is validated and versioned.

### Tokenizer Format

HuggingFace BPE JSON format (`tokenizer.json`): **C0** — token IDs must not change.

### Shard Format

Raw binary format (`train.bin`, `val.bin`), `meta.json` schema: **C0** — immutable.

### Checkpoint Schema

PyTorch `.pt` format, `checkpoint_version=1`, all required payload keys: **C0** — existing checkpoints remain loadable.
Safetensors export (`.safetensors`): **C0** — model-only export preserved.

### Model Configuration

`LocalForgeConfig` field names and types: **C0** until model architecture version is bumped.

### Model Forward Signature

`LocalForgeSLM.forward(idx, targets) → (logits, loss)`: **C0** — preserved through adapter.

### Python APIs

Public symbols in audited modules: **C0** or **C1** depending on subsystem. See `CLI_AND_API_COMPATIBILITY.md`.

---

## 3. Compatibility Guarantees

### C0 Guarantees

- A C0 interface must produce byte-for-byte or semantically identical output from the same input.
- A C0 format must be loadable by both the legacy code and any new code without conversion.
- Violation of a C0 guarantee is a **Critical** regression.

### C1 Guarantees

- A C1 interface adds a Sovereign-compatible wrapper without changing the underlying behavior.
- The legacy path must remain independently testable without the adapter.
- The adapter must have explicit version contracts and input/output schemas.
- Violation of adapter contract is a **High** regression.

### C2 Guarantees

- Translation is lossless and reversible.
- Round-trip tests verify that original → translated → back-to-original produces the same result.
- Original artifact is preserved (not overwritten).
- Translation creates a new versioned artifact.

### C3 Guarantees

- Breaking changes require: new version number, migration utility, backup, documentation, compatibility tests, user approval, and rollback.
- Users must receive clear notification and migration instructions.
- The previous version must remain loadable for the support period.

---

## 4. Compatibility Testing Requirements

| Interface Type | Required Test | Wave |
|---|---|---|
| CLI commands | Golden-output tests per command | Wave 2 |
| Configuration schemas | Round-trip load/save tests | Wave 2 |
| Tokenizer format | Encode/decode round-trip with same inputs | Wave 2 |
| Shard format | Token count and sequence boundary tests | Wave 2 |
| Checkpoint format | Load → model forward → same output shape | Wave 2 |
| Model configuration | Config load → parameter count match | Wave 2 |
| Python API | Adapter input/output contract tests | Wave 13 |
| Training resume | Resume → matching next_iteration and loss behavior | Wave 13 |
| Inference output | Greedy deterministic output tests | Wave 13 |

---

## 5. Compatibility Breaking-Change Policy

A compatibility break (C3 or higher) requires:

1. Written proposal documenting what is changing and why C0–C2 is not feasible
2. New version number in the affected schema or format
3. Migration utility that converts old format to new format
4. Backup of original before conversion
5. Round-trip or equivalence test
6. User-facing migration guide
7. Warning period before the old format stops being created
8. Project-owner written approval before breaking change is deployed
9. Decision ledger entry (SOV-DEC-xxx)
10. Rollback plan tested before deployment
