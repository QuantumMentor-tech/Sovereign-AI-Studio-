# ADR-MIG-002: Adapter-First Integration

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

ForgeMind Studio modules contain working, tested business logic. Rewriting them immediately for structural alignment would risk introducing regressions and breaking the test suite. The correct integration strategy is to wrap first, rewrite later (if ever needed).

## Decision

ForgeMind modules are first exposed through thin adapter wrappers that provide Sovereign-compatible interfaces without duplicating or modifying the underlying logic. Rewriting a module may be considered later only after the adapter proves the interface is correct and complete.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Rewrite immediately | High regression risk; loses tested behavior; expensive |
| Direct import without adapter | Tightly couples Sovereign components to ForgeMind internals; cannot be replaced later |
| Subprocess-only integration | More brittle than direct import; harder to propagate errors and cancellation |

## Benefits

- ForgeMind modules remain testable independently
- Adapter interface can be tested against ForgeMind behavior
- Future rewrite is possible without changing Sovereign's internal API
- Rollback is trivial — remove adapter, call ForgeMind directly

## Risks

- Adapter adds a layer of complexity and latency
- Adapter may become a maintenance burden if ForgeMind changes

## Compatibility Impact

C0 for underlying ForgeMind behavior; C1 for Sovereign interface.

## Data Impact

No data changes — adapters read and write through existing ForgeMind functions.

## Security Impact

Adapters must enforce `weights_only=True` for checkpoint loading (addressing SEC-01/SEC-02).

## Rollback Impact

Removing or bypassing the adapter restores direct ForgeMind behavior.

## Validation

Contract tests verify adapter inputs and outputs. Dual-run tests verify adapter output matches direct ForgeMind output.

## Revisit Conditions

If a ForgeMind module is fundamentally incompatible with Sovereign's job model, a targeted rewrite of that module may be planned.
