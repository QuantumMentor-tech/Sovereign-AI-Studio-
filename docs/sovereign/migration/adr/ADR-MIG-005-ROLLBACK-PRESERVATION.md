# ADR-MIG-005: Rollback Required for Every Wave

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

Migration failures can corrupt user data, break workflows, or create unrecoverable states if rollback is not planned before the wave begins. Rollback must be practical, non-destructive, and tested.

## Decision

Every migration wave must define: previous Git reference, previous schema version, previous artifact format, previous configuration, rollback trigger conditions, non-destructive restoration procedure, and data preservation method. Rollback must be tested before Gate E is passed for any cutover.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Rollback only for critical waves | Non-critical waves can fail in ways that compound; rollback cost is low compared to recovery cost |
| Forward-only migration | No recovery path; unacceptable for user data |
| Manual recovery only | Not reproducible; recovery time too long |

## Benefits

- Every failure has a defined recovery path
- Users never lose data due to migration
- Rollback confidence enables faster, less risk-averse migration

## Risks

- Rollback procedures add documentation overhead
- Testing rollback requires extra CI infrastructure

## Compatibility Impact

Rollback restores the previous compatibility state exactly.

## Data Impact

Rollback must not require deleting user artifacts. Source artifacts always preserved.

## Security Impact

Rollback does not introduce new attack surface — it restores the previous state.

## Rollback Impact

N/A — this ADR defines the rollback requirement itself.

## Validation

Rollback test confirmation is required for Gate E evidence package.

## Revisit Conditions

If a specific wave has no rollback risk (documentation-only), the rollback requirement is noted as "not applicable" with justification.
