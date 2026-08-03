# ADR-MIG-001: Incremental Wave-by-Wave Migration

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

ForgeMind Studio is a complete, working codebase. Migrating to Sovereign AI Studio requires a strategy that preserves working behavior throughout the transition, allows verification at each stage, and provides rollback if any stage fails.

## Decision

Migrate using controlled waves, where each wave is scoped to one area of the platform. Each wave requires: defined scope, Gate A through Gate C, rollback point, and evidence package before the next wave begins.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Big-bang rewrite | No rollback possible; all risk concentrated; months of broken state |
| Feature-flag migration of everything at once | Too many flags to manage; undefined interaction between parallel paths |
| Module-by-module migration without gates | No defined evidence; progress unverifiable; regressions accumulate |

## Benefits

- Every wave is independently verifiable
- Rollback is always defined
- ForgeMind continues working throughout
- Team can detect and fix problems before they compound

## Risks

- Migration takes longer (multiple phases over months)
- Multiple modes in coexistence adds complexity

## Compatibility Impact

No compatibility breaks occur until a subsystem passes Gate E.

## Data Impact

No data moves until Wave 5 (registry) and explicitly approved later.

## Security Impact

Security state is verifiable at each wave gate.

## Rollback Impact

Every wave has a Git reference rollback point.

## Validation

Gate C must be passed before the next wave begins.

## Revisit Conditions

If a wave-level failure requires emergency recovery, the incremental model allows targeted rollback.
