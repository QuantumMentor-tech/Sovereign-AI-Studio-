# legacy/

> **Purpose:** Future home for preserved legacy systems during controlled migration
> **Status:** Reserved
> **Owner Phase:** Determined per subsystem migration plan
> **Runtime code allowed now:** No (ForgeMind remains at repository root)

---

## Purpose

The `legacy/` directory is the approved future home for legacy systems that are preserved
and wrapped as Sovereign AI Studio is developed. Moving a system into `legacy/` is a
formal migration step — not a routine refactoring.

## Current State

**No legacy source code has been moved into this directory.**

The active ForgeMind Studio implementation remains at the repository root (alongside
`main.py`, `src/`, `tests/`, `config/`, etc.). This is intentional and will remain
true until an approved, tested migration step moves or wraps ForgeMind safely.

## Planned Systems

| Directory | System | Migration Phase | Status |
|---|---|---|---|
| `legacy/forgemind/` | ForgeMind Studio + NanoText-Core | Phase 15 (Model Lab integration) or later | Reserved — source NOT yet moved |

## Migration Requirements

Moving any system into `legacy/` requires:

1. Compatibility harness established and passing
2. Import paths analyzed and protected
3. CLI validation complete (golden output tests passing)
4. Artifact validation complete (tokenizer, shard, checkpoint)
5. Test validation complete (all baseline tests passing from new location)
6. Rollback plan defined and tested
7. A dedicated approved implementation step (not part of routine refactoring)
8. Project-owner written approval

**No developer or AI coding agent may move legacy source merely to make the tree look
cleaner. A move requires a dedicated approved migration step.**

## Reference Documents

- [`docs/sovereign/migration/MIGRATION_WAVES_AND_GATES.md`](../docs/sovereign/migration/MIGRATION_WAVES_AND_GATES.md) — Wave 2 covers legacy placement
- [`docs/sovereign/engineering/LEGACY_ROOT_TRANSITION_POLICY.md`](../docs/sovereign/engineering/LEGACY_ROOT_TRANSITION_POLICY.md) — Full transition policy
