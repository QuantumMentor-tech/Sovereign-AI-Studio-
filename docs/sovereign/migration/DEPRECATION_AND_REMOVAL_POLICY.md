# Deprecation and Removal Policy

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Deprecation Policy

A legacy component or interface may be deprecated when ALL of the following are true:

1. A verified replacement exists and passes all compatibility tests
2. The replacement has been adopted through at least one complete release cycle
3. Compatibility tests confirm the replacement covers all documented use cases
4. Documentation for the migration path from deprecated to replacement exists
5. A deprecation warning is emitted when the deprecated interface is used
6. A minimum support period has been announced
7. The project owner approves the deprecation decision
8. A decision ledger entry (SOV-DEC-xxx) records the deprecation

### Minimum Support Periods

| Interface Type | Minimum Support Period After Deprecation |
|---|---|
| CLI commands | 2 release cycles or 6 months, whichever is longer |
| Python public APIs | 2 release cycles or 6 months |
| Configuration schemas | 3 release cycles or 1 year |
| Artifact formats (tokenizer, shard, checkpoint) | 3 release cycles or 1 year |
| Test interfaces | 1 release cycle |

---

## 2. Removal Policy

A legacy component may only be removed when ALL of the following are true:

1. It has no active dependents in the codebase
2. An equivalent or approved replacement exists
3. Compatibility data is fully migrated (no user data loss)
4. The deprecation support period has fully elapsed
5. The rollback period for the replacement has ended
6. Security and privacy review passes
7. Documentation is updated to remove references to the deprecated interface
8. Release notes include the removal notice
9. The project owner gives explicit written approval
10. A decision ledger entry (SOV-DEC-xxx) records the removal
11. A dedicated removal step is planned and scheduled

### Important: Step 6 Must Not Remove Anything

Step 6 is a planning document. **Nothing is removed in Step 6.**
This policy applies to future phases.

---

## 3. Prohibited Deprecation Reasons

The following are **not** valid reasons to deprecate a legacy component:

| Invalid Reason | Why It Is Prohibited |
|---|---|
| New code looks cleaner | Aesthetic preference is not a compatibility justification |
| A different library is fashionable | Library preference does not justify breaking user workflows |
| A coding agent prefers another style | Agent preferences do not override user and product requirements |
| The UI no longer exposes the feature | UI changes do not make CLI or API interfaces obsolete |
| Tests are inconvenient to maintain | Inconvenient tests protect real compatibility; they must be fixed, not deleted |
| The old interface is slower | Performance is addressed through optimization, not silent removal |

---

## 4. Deprecation Warning Requirements

When a deprecated interface is called:

1. A clear warning message must be emitted (to stdout or logs)
2. The warning must identify the deprecated interface by name
3. The warning must indicate what to use instead
4. The warning must indicate when support will end
5. The warning must not suppress or replace the normal output

### Example Warning Pattern (future implementation)

```
[DEPRECATION WARNING] python main.py --health-check is deprecated.
Use: sovereign diagnostics health
This command will be removed in Sovereign AI Studio v2.0.
Migration guide: docs/sovereign/migration/CLI_AND_API_COMPATIBILITY.md
```

---

## 5. Legacy CLI Removal Prerequisites

The ForgeMind CLI (`python main.py`) may only be removed when:

1. A full Sovereign CLI provides equivalent functionality
2. All documented ForgeMind CLI commands have Sovereign equivalents
3. The Sovereign equivalents have passed dual-run comparison tests
4. A migration guide is published
5. The legacy CLI has been in deprecated state for the minimum support period
6. The ForgeMind test suite continues to pass (verifying no regressions in the logic)
7. All user-facing documentation updated
8. Project owner gives explicit written approval

**Estimated earliest possible phase:** Post-Phase 15 (after Wave 13 cutover is complete and verified)

---

## 6. Artifact Format Removal Prerequisites

A legacy artifact format (e.g., `checkpoint_version=1`) may only be retired when:

1. All users have been given tools to convert their artifacts
2. Conversion utility has been publicly available for the support period
3. The new format has been stable for at least one full release cycle
4. No known artifacts in the old format remain unverified-convertible
5. Project owner approves

**Note:** Original artifact files are never deleted. They may become unsupported (C6) meaning
the platform will no longer create new artifacts in that format, but existing files
can still be inspected.
