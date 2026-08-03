# ADR-MIG-006: Legacy CLI Coexistence

**Status:** Accepted for migration planning
**Date:** 2026-08-03

## Context

ForgeMind Studio's Python CLI is the primary user interface for all current workflows. Users, automation scripts, and documentation depend on these commands. Removing or changing CLI behavior during migration would break all existing workflows without warning.

## Decision

The ForgeMind CLI (`python main.py [command]`) remains fully functional, semantically unchanged throughout the migration. New Sovereign CLI commands may be added alongside it. ForgeMind CLI commands are only deprecated after equivalent Sovereign commands exist, pass compatibility tests, and receive project-owner approval.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Replace CLI immediately with Sovereign CLI | No transition period; breaks all existing documentation and automation |
| Deprecate silently when UI is ready | UI visibility does not make CLI deprecated |
| Wrap ForgeMind CLI in Sovereign CLI early | Wrapping without verification can introduce subtle behavioral differences |

## Benefits

- No workflow disruption for current users
- All existing documentation remains accurate
- Migration can proceed independently of CLI replacement
- CLI coexistence provides a safety net throughout migration

## Risks

- Two CLIs require dual maintenance during transition
- Users may not discover new Sovereign CLI commands

## Compatibility Impact

ForgeMind CLI: C0 throughout migration. New Sovereign CLI: additive, does not conflict.

## Known Issues to Fix Before Transition

From Phase 1 Step 1 audit:
1. `charmap` UnicodeEncodeError on Windows (fix `PYTHONUTF8=1` in Wave 2)
2. `run_deep_health_checks` NameError (fix call site in Wave 2 or Wave 13 adapter)
3. Traceback leakage in error handler (fix in Wave 2)

## Rollback Impact

CLI behavior rollback is a git rollback to the previous wave commit.

## Validation

Golden CLI output tests capture expected behavior. Regression = any test failure.

## Revisit Conditions

When a verified Sovereign CLI is deployed and all ForgeMind CLI commands have documented equivalents, the deprecation process begins.
