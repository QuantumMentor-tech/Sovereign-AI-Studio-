# ADR-011: Legacy Model Lab Integration

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

ForgeMind Studio and NanoText-Core represent a complete, tested, working SLM development
pipeline. This pipeline must become the Sovereign Model Lab. The integration must not break
any existing ForgeMind functionality, must not change any existing CLI behavior, must not
change any config schemas, tokenizer formats, shard formats, or checkpoint formats, and must
remain protected by the `FORGEMIND_COMPATIBILITY_CONTRACT.md`.

## Decision

Wrap ForgeMind modules behind a **ForgeMind Compatibility Adapter** rather than rewriting or
restructuring them immediately. The adapter imports ForgeMind Python modules directly and
translates their API into the Sovereign backend's job and service model.

No ForgeMind source file is modified in this integration. The adapter is a new layer, not
a modification of existing code.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Rewrite ForgeMind modules from scratch | Destroys existing tests, breaks CLI, high risk, no benefit |
| Subprocess-only integration (CLI wrapping) | More brittle; harder to capture progress events; harder to cancel |
| Directly expose ForgeMind modules to agents | Agents would depend on ForgeMind internals; no boundary; migration becomes impossible |
| Delay integration to version 1.0 | Model Lab is a key feature; delaying until v1.0 makes it out of scope for most users |

## Adapter Rules

1. The adapter must never modify ForgeMind source files
2. The adapter must never change ForgeMind CLI behavior
3. The adapter imports ForgeMind modules directly via Python import (not subprocess) where feasible
4. The adapter translates ForgeMind exceptions to Sovereign error types
5. The adapter handles known ForgeMind issues gracefully (e.g., `run_deep_health_checks` NameError)
6. The adapter provides progress streaming via structured events (not raw console output)
7. The adapter supports job cancellation by coordinating with ForgeMind's training loop

## Known ForgeMind Issues to Handle in Adapter

From the Phase 1 Step 1 audit:
- `run_deep_health_checks` NameError in `src/diagnostics.py` — adapter must handle gracefully
- Windows charmap encoding issue — adapter must set `PYTHONUTF8=1` in process environment
- `torch.load()` without `weights_only=True` — adapter must pass `weights_only=True`

## Compatibility Requirements

The following must be preserved exactly (from FORGEMIND_COMPATIBILITY_CONTRACT.md):
- All four JSON config schemas
- Tokenizer format (HuggingFace BPE JSON)
- Shard format (raw binary + meta.json schema)
- Checkpoint schema (checkpoint_version=1 + all payload keys)
- Model forward signature
- All CLI commands

## Validation Plan

- Phase 14: All 103 passing ForgeMind tests continue to pass after adapter implementation
- Phase 14: CLI commands work when called directly (not via adapter)
- Phase 14: Adapter correctly cancels a training job
- Phase 14: Adapter correctly handles the run_deep_health_checks NameError
- Phase 14: `weights_only=True` used in all checkpoint load calls through adapter

## Revisit Conditions

- ForgeMind modules are significantly restructured with a formal migration plan (Phase 1 Step 6+)
- A new version of NanoText-Core requires updating the adapter interface
