# Dual-Run, Shadow, and Cutover Strategy

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Dual-Run Strategy

Dual-run runs both the legacy path and the new path on the same approved test input.
Outputs are compared before any cutover decision.

### Comparison Categories

| Category | Description | Blocks Cutover |
|---|---|---|
| Exact match | Outputs are byte-for-byte identical | No (expected) |
| Semantically equivalent | Same meaning, different formatting | No (approved difference) |
| Expected difference | Documented architectural difference (e.g., streaming vs. batch) | No (pre-approved) |
| Performance difference | Same result, different timing | No (if within threshold) |
| Precision difference | Floating-point variance in loss values | Conditional (must be documented) |
| Error difference | Different error messages for same failure | Conditional (must be documented) |
| Unexplained difference | Output differs without documented reason | **Yes — blocks cutover** |

### Dual-Run Requirements per Subsystem

| Subsystem | Input | Expected Match Type |
|---|---|---|
| Data cleaning pipeline | Sample `.txt` files | Exact match on cleaned text and report |
| Tokenizer training | Cleaned corpus | Exact match on vocab size and special token IDs |
| Token encoding/decoding | Fixed test strings | Exact match on token IDs |
| Shard generation | Known token sequence | Exact match on binary output |
| Batch loading | Fixed shard + seed | Exact match on token ID tensors |
| Model configuration | Known config JSON | Exact match on `LocalForgeConfig` fields |
| Model forward pass | Fixed input tensor | Exact match on output shape; precision difference allowed in loss value |
| Checkpoint save/load | Known checkpoint payload | Exact match on all required fields |
| Training resume | Known checkpoint + 2 iterations | Semantically equivalent (step count, loss trend) |
| CLI commands | Known inputs | Exact match on exit code; expected difference on Rich emoji output |
| Diagnostics | Known project state | Semantically equivalent status fields |

---

## 2. Shadow Mode

Shadow mode runs the legacy path for user-visible results, while the new path runs
in parallel only for comparison. The new path does not alter user data in shadow mode.

### Rules

- Legacy path always produces the result shown to the user in shadow mode
- New path runs in a sandboxed context with no write access to user artifacts
- Any difference in output is logged for analysis
- Shadow mode does not activate automatically — it is explicitly enabled per subsystem
- Shadow mode does not duplicate private data into a new location without approval

### Shadow Mode Application

Shadow mode is most useful for:
- Training job output comparison (loss curves, checkpoint quality)
- Inference output comparison (token distributions, stop behavior)
- Diagnostics output comparison (status field values)

---

## 3. Cutover Strategy

Cutover is **per-subsystem**, not a single global event.

### Cutover Prerequisites

A subsystem may only cut over when ALL of the following are true:

1. Replacement is complete and tested
2. All compatibility requirements for this subsystem are mapped (from `MIGRATION_REQUIREMENTS_MAPPING.md`)
3. Dual-run comparison shows no unexplained differences
4. Security review passes for this subsystem
5. Privacy review passes for this subsystem
6. Performance is within the defined acceptable range
7. Rollback has been tested — not just planned
8. Documentation is complete
9. All known differences are classified and approved
10. Project owner has given written approval for this subsystem cutover

### Cutover Types

| Type | Description | Example |
|---|---|---|
| Per command | One CLI command routes to new implementation | `--health-check` fixed in Phase 2 |
| Per subsystem | One ForgeMind module replaced by Sovereign service | Training loop → Sovereign training job |
| Per workspace | New workspaces use new system; old workspaces still use legacy | Phase 15 Model Lab |
| Per artifact type | New artifacts created in new format; old artifacts remain in legacy format | Future checkpoint format upgrade |
| Per feature flag | New behavior enabled via flag | Development builds only |
| Per release | Full cutover at a named release milestone | Version 1.0 final release |

### Avoiding Global Cutover

A single global cutover event (switching everything at once) is not planned and not permitted.
The risk of a global cutover is catastrophic rollback if any subsystem fails.

---

## 4. Post-Cutover Rollback Period

After cutover for any subsystem:
- Legacy path remains available and callable for a minimum of one full release cycle
- Feature flag default is changed from `"adapter"` to `"native"` but `"adapter"` remains an option
- Users who discover regressions can request rollback within the defined period
- Rollback period length is determined per subsystem based on risk

---

## 5. Cutover Evidence Package

Before cutover is approved, the following must exist:

1. Dual-run report showing no unexplained differences
2. Compatibility test pass report
3. Security review sign-off
4. Privacy review sign-off
5. Performance comparison
6. Rollback test confirmation
7. Documentation checklist
8. Project owner approval record
9. Decision ledger entry
