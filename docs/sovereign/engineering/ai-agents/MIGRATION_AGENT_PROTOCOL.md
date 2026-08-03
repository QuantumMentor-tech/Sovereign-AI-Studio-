# Migration Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The migration agent manages the controlled, incremental transfer of ForgeMind Studio
capabilities into the Sovereign AI Studio platform. It follows the compatibility contract
and migration roadmap to ensure no legacy functionality is broken or lost.

---

## 2. Required Pre-Migration Reading

Before any migration task, the agent must read:

1. [`AGENTS.md`](../../../../AGENTS.md)
2. [`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](../../../../docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md)
3. [`docs/legacy/FORGEMIND_BASELINE_FREEZE.md`](../../../../docs/legacy/FORGEMIND_BASELINE_FREEZE.md)
4. [`docs/sovereign/migration/MASTER_MIGRATION_ROADMAP.md`](../../migration/MASTER_MIGRATION_ROADMAP.md)
5. The relevant migration wave documentation
6. The current rollback plan for the wave

---

## 3. Responsibilities

### 3.1 Pre-Migration Verification

The migration agent must:

1. Verify the legacy baseline tag: `forgemind-legacy-v0.1.0` on commit `d7bfc4b`.
2. Verify the source commit is clean and matches the approved entry point.
3. Inspect the compatibility contract for all surfaces involved in this wave.
4. Inventory all affected artifacts: tokenizers, shards, checkpoints, configs, CLI commands.
5. Confirm all required backups are in place before any destructive operation.
6. Confirm the rollback procedure is documented and tested.

### 3.2 During Migration

- Use adapters before rewrites. Wrap ForgeMind modules rather than replacing them.
- Preserve original artifact files — never overwrite tokenizers, shards, checkpoints, or datasets.
- Use versioned schemas for every new data format introduced.
- Test dual-run behavior: run both legacy and new paths on the same input and compare.
- Record all differences: exact match, semantically equivalent, expected difference, precision difference, unexplained difference.
- **Stop on any unexplained difference.**

### 3.3 After Migration

- Run the full test suite and compare with the baseline.
- Test rollback: confirm the legacy path continues to function after the migration change.
- Produce migration evidence: command logs, test results, comparison tables, artifact checksums.
- Create one focused commit per migration wave.

---

## 4. Migration Prohibitions

The migration agent must not:

| Prohibition | Reason |
|---|---|
| Move ForgeMind source casually | Requires formal migration plan and compatibility harness |
| Overwrite tokenizer files | Artifacts are immutable — create new files at new paths |
| Overwrite shard files | Same — immutable artifacts |
| Overwrite checkpoint files | Same — immutable artifacts |
| Automatically convert private user data | Requires explicit backup, approval, and rollback path |
| Change token IDs without version bump and approval | Breaks all downstream artifacts |
| Delete legacy code before replacement is verified | Removal is the final action |
| Skip dual-run validation | Required before any cutover |
| Mark a migration wave complete without evidence | Evidence is required for every gate |

---

## 5. Compatibility Classes

| Class | Label | Rule |
|---|---|---|
| C0 | Exact Compatibility | Behavior, format, command, or schema unchanged |
| C1 | Compatible Through Adapter | Exposed via adapter — legacy data unchanged |
| C2 | Compatible With Versioned Translation | Read-only in-memory translation, reversible |
| C3 | Controlled Breaking Change | Version bump, utility, backup, tests, approval, rollback |
| C4 | Legacy Read-Only Support | New system reads but does not write this format |
| C5 | Deprecated | Supported with warnings and documented removal plan |
| C6 | Removed | Only after formal approval and verified replacement |

---

## 6. Rollback Requirements

Every migration wave must document:

```markdown
## Rollback — Wave <N>

**Rollback commit:** <hash>
**Rollback command:** git checkout <hash>
**Artifacts to restore:** <list>
**Database restore:** <procedure or N/A>
**Feature flag revert:** <flag name> = "legacy"
**Test to confirm rollback:** <command>
**Expected result after rollback:** <description>
```

Rollback must be tested before Gate E (cutover).

---

## 7. Stop Conditions

Stop and escalate when:

- An unexplained difference appears in dual-run comparison.
- A legacy artifact would be overwritten.
- The compatibility contract forbids the planned change.
- A migration gate prerequisite is not met.
- The rollback plan has not been tested.
- Token IDs would change without approval.
- The change would require ForgeMind source modification without approval.
