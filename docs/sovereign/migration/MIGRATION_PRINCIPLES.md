# Migration Principles

> **Status:** Confirmed for Phase 1 Step 6

These principles are binding on all migration work. A principle may only be revised by a
project-owner decision recorded in the decision ledger.

---

## Principle 1 — Preserve Before Change

**Meaning:** Every migration action begins from a known Git reference and a verified test baseline.

**Required:** Identify and verify the source commit before any wave begins. Run existing tests and confirm the baseline. Record the reference in the migration evidence package.

**Forbidden:** Beginning migration work on an unverified or uncommitted state.

---

## Principle 2 — Adapter Before Rewrite

**Meaning:** Existing ForgeMind behavior should first be accessed through adapters. Do not rewrite working logic merely to align it with the new structure.

**Required:** Define the adapter interface first. Test the adapter against existing behavior. Rewrite only after adapter proves the interface is correct and sufficient.

**Forbidden:** Rewriting ForgeMind modules purely for structural cleanliness before a verified replacement exists.

---

## Principle 3 — One Subsystem at a Time

**Meaning:** Each migration wave is scoped to one area of the platform. Multiple subsystems must not migrate simultaneously without separate, independently validated scope for each.

**Required:** Define scope, compatibility tests, migration plan, rollback, evidence requirements, and approval per subsystem.

**Forbidden:** Migrating the entire repository in a single operation.

---

## Principle 4 — Compatibility Is Explicit

**Meaning:** Compatibility must be tested and documented, not assumed. "It probably works" is not a compatibility claim.

**Required:** Every compatibility claim must have a test, a golden output, or a round-trip proof.

**Forbidden:** Claiming compatibility without a documented test.

---

## Principle 5 — Data Is More Valuable Than Structure

**Meaning:** The physical location of source files is secondary to preserving datasets, tokenizers, shards, checkpoints, configurations, and project history.

**Required:** Ensure all valuable artifacts are registered, hashed, and have defined rollback paths before any structural change occurs.

**Forbidden:** Moving repository structure before artifact safety is verified.

---

## Principle 6 — No Silent Conversion

**Meaning:** No artifact (config, tokenizer, shard, checkpoint) may be automatically converted without backup, version detection, validation, user approval, a conversion report, and a rollback path.

**Required:** All conversion is explicit, logged, reversible, and subject to user review.

**Forbidden:** Startup-time automatic conversion, silent format migration, or background conversion jobs.

---

## Principle 7 — Dual Operation Before Cutover

**Meaning:** Where feasible, legacy and new pathways should run side by side before the new path replaces the legacy path.

**Required:** Define dual-run inputs, comparison criteria, and acceptable difference categories. Document all unexplained differences before cutover.

**Forbidden:** Retiring a legacy path before dual-run comparison is complete and approved.

---

## Principle 8 — Legacy CLI Remains Available

**Meaning:** The ForgeMind Python CLI remains usable and semantically unchanged until an equivalent Sovereign behavior is verified, documented, and approved.

**Required:** Every ForgeMind CLI command remains operational throughout migration. New Sovereign CLI commands may be added alongside legacy commands.

**Forbidden:** Removing or silently changing ForgeMind CLI commands before an approved, tested replacement exists.

---

## Principle 9 — Failure Must Be Reversible

**Meaning:** Every migration wave must define a return point. Migration failures must not leave the project in an unrecoverable state.

**Required:** Every wave defines a rollback procedure, tests the rollback, and retains the source artifacts.

**Forbidden:** Designing waves where rollback requires destructive operations such as `git reset --hard`, data deletion, or artifact recreation from scratch.

---

## Principle 10 — Removal Is the Final Action

**Meaning:** Legacy code may only be removed after its replacement exists, passes compatibility gates, has been adopted, the rollback period has completed, and the project owner explicitly approves.

**Required:** Removal is tracked in the decision ledger. A dedicated removal step is scheduled. Documentation and release notes are updated.

**Forbidden:** Removing legacy components to reduce noise, because a new library is fashionable, because a coding agent prefers a different style, or because tests are inconvenient.

---

## Prohibited Migration Behaviors

The following are prohibited at all stages of migration:

- Automatically converting artifacts on application startup
- Moving private datasets without explicit user approval
- Uploading any local artifact to an external service
- Overwriting existing tokenizer files, shard files, or checkpoints
- Changing tokenizer token IDs silently
- Changing checkpoint schema fields without version bump and migration utility
- Loading untrusted checkpoint files without `weights_only=True`
- Weakening test assertions to make migration pass
- Deleting test files that cover legacy behavior
- Silently changing CLI command semantics
- Silently changing Python function signatures or return types
- Using permanent feature flags as a substitute for architecture decisions
- Claiming a migration wave is complete without the required evidence package
- Starting the next wave before the current wave passes Gate C
- Removing a legacy component before the rollback period ends
