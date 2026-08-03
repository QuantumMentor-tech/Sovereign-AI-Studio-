# Master Migration Roadmap

> **Status:** Plan defined — Phase 1 Step 6
> **Migration status:** Not started

---

## 1. Executive Summary

ForgeMind Studio is a complete, tested, working SLM development toolkit. It must become
the Sovereign Model Lab foundation of Sovereign AI Studio — without a destructive rewrite,
without breaking existing CLI behavior, without losing artifacts, and without creating
unrecoverable states.

The migration is **incremental**, **adapter-first**, **test-driven**, and **reversible**.
Each wave is scoped to one area of the platform, requires compatibility evidence before
proceeding, and has a defined rollback path.

ForgeMind Studio continues to function normally throughout the entire migration. The
ForgeMind CLI remains available until a verified, approved Sovereign replacement exists.

---

## 2. Migration Goals

| Goal | Description |
|---|---|
| Preserve working behavior | Every ForgeMind capability that works today must continue to work |
| Maintain rollback at every stage | Each wave defines a return point |
| No silent format changes | Tokenizer IDs, shard formats, checkpoint schemas — unchanged without explicit approval |
| Test before cutover | Legacy and new paths must be compared before any path is retired |
| CLI continuity | ForgeMind CLI remains functional throughout the migration |
| Artifact immutability | Existing datasets, shards, tokenizers, and checkpoints are never overwritten |
| Privacy by default | No private data moves between systems without user approval |
| Honest progress | Migration status is documented per wave; no premature completion claims |

---

## 3. Migration Principles

See `MIGRATION_PRINCIPLES.md` for the complete set. Summary:

1. Preserve before change
2. Adapter before rewrite
3. One subsystem at a time
4. Compatibility is tested, not assumed
5. Data is more valuable than structure
6. No silent conversion
7. Dual operation before cutover
8. Legacy CLI remains available
9. Failure must be reversible
10. Removal is the final action

---

## 4. Migration Wave Overview

| Wave | Label | Owner | Status |
|---|---|---|---|
| 0 | Baseline Preservation | Phase 1 | **Complete** |
| 1 | Repository Governance Foundation | Phase 2 Steps 7–12 | Planned |
| 2 | Legacy Placement and Compatibility Harness | Phase 2 | Planned |
| 3 | Desktop Shell | Phase 3 | Planned |
| 4 | Local Backend Foundation | Phase 4 | Planned |
| 5 | Storage and Registry Foundation | Phase 5 | Planned |
| 6 | Local Model Runtime | Phase 6 | Planned |
| 7 | Provider Gateway | Phase 7 | Planned |
| 8 | Sovereign Core and Tools | Phases 8–9 | Planned |
| 9 | Memory and Knowledge | Phase 10 | Planned |
| 10 | Specialist MVP | Phase 11 | Planned |
| 11 | Advanced Agents | Phases 12–13 | Planned |
| 12 | Teacher-Student Improvement | Phase 14 | Planned |
| 13 | Full Model Lab Integration | Phase 15 | Planned |
| 14 | Security and Hardening | Phases 16–17 | Planned |
| 15 | Packaging and Release | Phase 18 | Planned |

---

## 5. Phase Ownership

| Phase | Wave(s) | Key Migration Work |
|---|---|---|
| Phase 1 Steps 1–6 | Wave 0 | Audit, freeze, vision, scope, architecture, migration plan |
| Phase 2 Steps 7–12 | Waves 1–2 | Monorepo structure, governance, legacy placement |
| Phase 3 | Wave 3 | Desktop shell — no ForgeMind changes |
| Phase 4 | Wave 4 | Backend foundation — ForgeMind behind read-only adapters |
| Phase 5 | Wave 5 | Storage and registry — legacy artifacts registered without relocation |
| Phase 6 | Wave 6 | Local model runtime — NanoText-Core remains separate |
| Phase 7 | Wave 7 | Provider gateway — no ForgeMind impact |
| Phases 8–9 | Wave 8 | Sovereign Core — ForgeMind actions become permission-controlled jobs |
| Phase 10 | Wave 9 | Memory — no automatic ForgeMind data ingestion |
| Phase 11 | Wave 10 | Specialist MVP — no ForgeMind dependency |
| Phases 12–13 | Wave 11 | Advanced agents |
| Phase 14 | Wave 12 | Teacher-student — may use approved ForgeMind artifacts |
| Phase 15 | Wave 13 | Full Model Lab integration — ForgeMind adapter, dual-run, cutover |
| Phases 16–17 | Wave 14 | Security hardening |
| Phase 18 | Wave 15 | Packaging and release |

---

## 6. Migration Gate Summary

| Gate | Type | Description |
|---|---|---|
| Gate A | Entry | Approved source, clean tree, baseline tests, rollback point |
| Gate B | Implementation | Wave-scoped change, compatibility tests added, no regressions |
| Gate C | Validation | Unit, integration, compatibility, golden-output, artifact round-trip |
| Gate D | Dual-Run | Legacy and new paths compared; unexplained differences block progress |
| Gate E | Cutover | Replacement complete, rollback tested, project owner approves |
| Gate F | Deprecation | Adoption period, warnings, migration guide, removal decision |

Every wave must pass Gate A before work begins and Gate C before declaring completion.
Waves involving replacement of active ForgeMind paths require Gate D and Gate E.

---

## 7. Key Dependencies

| Dependency | Required Before |
|---|---|
| Monorepo structure (Phase 2 Step 7) | Legacy placement and compatibility harness |
| ForgeMind compatibility adapter | Model Lab jobs (Phase 15) |
| Local model runtime (Phase 6) | NanoText-Core inference via Sovereign |
| Storage and registry (Phase 5) | Artifact tracking without relocation |
| Security hardening (Phases 16–17) | Production beta |

---

## 8. Cutover Strategy

Cutover is **per-subsystem**, not a single global event.

Each ForgeMind subsystem cuts over independently when:
1. Replacement exists and passes compatibility tests
2. Dual-run comparison shows no unexplained differences
3. Security and privacy reviews pass
4. Rollback has been tested
5. Documentation is complete
6. Project owner approves

The ForgeMind CLI and all legacy artifact formats remain available throughout the migration.
A global cutover point does not exist.

---

## 9. Rollback Strategy

Every wave defines:
- Previous Git reference
- Previous schema version
- Previous artifact format
- Previous configuration
- Rollback trigger conditions
- Non-destructive restoration procedure

See `ROLLBACK_AND_DISASTER_RECOVERY.md` for full details.

---

## 10. Completion Definition

Phase 1 (the planning phase) is complete when Phase 1 Step 6 is approved.

Migration work begins in Phase 2, Step 7.

Full Model Lab integration is the final major migration milestone, targeted at Phase 15 (Step 93).

Legacy removal is permitted only after replacement is verified, adopted, and explicitly approved — which is not expected before Phase 15 or later.

---

## Wave 1 Partial Progress (Phase 2 Step 7)

**Date:** 2026-08-03

### Completed in Phase 2 Step 7

- Initial Sovereign AI Studio directory skeleton created
- Directory ownership documented
- Legacy future-location reserved (`legacy/forgemind/` — no source moved)
- Dependency-boundary documentation created
- Engineering documentation index established

### Still Required for Wave 1 Completion

- Workspace manager configuration (Phase 2 Step 8+)
- TypeScript build tooling
- Python workspace configuration
- Lint and formatter rules
- CI workflow
- Development environment documentation
- Bootstrap scripts
- Baseline CI test infrastructure

### ForgeMind Status

ForgeMind Studio remains at the repository root. No source moved or copied.
