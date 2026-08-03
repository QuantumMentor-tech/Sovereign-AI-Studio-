# ADR-MIG-003: Dual-Run Validation Before Cutover

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

Before any ForgeMind subsystem is retired and replaced by a Sovereign implementation, it is necessary to confirm that the new implementation produces equivalent results on real inputs.

## Decision

For every subsystem that has an active ForgeMind path and a new Sovereign path, both paths run on the same approved test input before cutover is permitted. Outputs are compared using the defined comparison categories. Unexplained differences block cutover.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Unit tests only | Unit tests do not catch integration regressions |
| Manual inspection only | Not reproducible; does not scale to all subsystems |
| Assume equivalence | Assumptions cause silent regressions |

## Benefits

- Regressions are caught before users are affected
- Comparison categories allow structured classification of differences
- Evidence of equivalence is documented and auditable

## Risks

- Dual-run requires more infrastructure (running two paths simultaneously)
- Some outputs are stochastic; controlled inputs with fixed seeds are required

## Compatibility Impact

Dual-run does not change any format; it is a validation procedure.

## Data Impact

Shadow mode must not duplicate private user data.

## Security Impact

Dual-run outputs must not include secrets or private prompts in comparison reports.

## Rollback Impact

If dual-run reveals unexplained differences, the new path is blocked and the legacy path continues.

## Validation

Dual-run comparison report is a required artifact for Gate D.

## Revisit Conditions

For highly stochastic outputs (e.g., creative writing), "exact match" is replaced by "semantic equivalence within defined tolerance."
