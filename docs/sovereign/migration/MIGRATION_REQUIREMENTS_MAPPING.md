# Migration Requirements Mapping

> **Status:** Confirmed for Phase 1 Step 6
> Maps P0 compatibility-related requirements to migration waves, gates, tests, and owner phases.

---

## Mapping Table

| Req ID | Requirement (summary) | Migration Wave | Migration Gate | Test Layer | Evidence | Rollback Strategy | Owner Phase |
|---|---|---|---|---|---|---|---|
| SOV-PRD-004 | ForgeMind CLI remains functional | Wave 2 | Gate C | Baseline + Golden | CLI golden output snapshots | Git rollback to Wave 1 | Phase 2 |
| SOV-CMP-001 | Checkpoint schema preserved | Wave 2 (harness) + Wave 13 (adapter) | Gate C, Gate D | Compatibility + Round-trip | Checkpoint load test report | Restore original .pt file | Phase 2/15 |
| SOV-CMP-002 | Tokenizer format preserved | Wave 2 (harness) + Wave 13 (adapter) | Gate C, Gate D | Compatibility + Round-trip | Token ID comparison report | Use original tokenizer.json | Phase 2/15 |
| SOV-CMP-003 | Shard format preserved | Wave 2 (harness) + Wave 13 (adapter) | Gate C, Gate D | Compatibility | Shard load and count report | Use original .bin files | Phase 2/15 |
| SOV-CMP-004 | Config schemas preserved | Wave 2 (harness) + Wave 5 (registry) | Gate C | Compatibility + Round-trip | Config round-trip report | Git rollback | Phase 2/5 |
| SOV-CMP-005 | CLI command names preserved | Wave 2 | Gate C | Baseline + Golden | Exit code and output snapshot | Git rollback | Phase 2 |
| SOV-CMP-006 | Model forward signature preserved | Wave 13 (adapter) | Gate C, Gate D | Compatibility + Dual-run | Forward pass shape report | Roll back adapter | Phase 15 |
| SOV-LAB-001 | ForgeMind tests continue to pass | All waves | Gate C (all) | Baseline | Test pass report per wave | Git rollback to previous wave | All phases |
| SOV-LAB-002 | Tokenizer compatibility preserved | Wave 13 | Gate D | Compatibility + Round-trip | Round-trip test report | Original tokenizer preserved | Phase 15 |
| SOV-LAB-003 | Shard compatibility preserved | Wave 13 | Gate D | Compatibility | Shard batch load test | Original shards preserved | Phase 15 |
| SOV-LAB-004 | Checkpoint compatibility preserved | Wave 13 | Gate D | Compatibility | Checkpoint load + shape test | Original checkpoint preserved | Phase 15 |
| SOV-LAB-005 | Training jobs report progress | Wave 13 | Gate C | Contract + Dual-run | Progress event comparison | Roll back training adapter | Phase 15 |
| SOV-LAB-006 | Training cancellation safe | Wave 13 | Gate C | Contract | Cancellation test report | Roll back training adapter | Phase 15 |
| SOV-LAB-007 | Failed training no corruption | Wave 13 | Gate C | Contract | Failure isolation test | Roll back training adapter | Phase 15 |
| SOV-LAB-008 | Model Lab diagnostics accessible | Wave 13 | Gate C | Contract | Diagnostics adapter test | Roll back diagnostics adapter | Phase 15 |
| SOV-LOC-001 | Local-only mode enforced | Wave 8 | Gate C, Gate D | Security + Privacy | Network audit in local-only mode | Roll back policy changes | Phase 8/10 |
| SOV-PRV-003 | No user data in training pipeline | Wave 9 (memory) + Wave 13 (training) | Gate C | Privacy | Data flow audit | Roll back ingestion config | Phase 14 |
| SOV-SEC-001 | No critical security findings at beta | Wave 14 | Gate C | Security | Security review sign-off | Roll back affected changes | Phase 16 |
| SOV-SEC-008 | No hardcoded secrets | All waves | Gate B (all) | Security | Secret scan CI gate | Remove from source; rotate | All phases |

---

## Orphaned Requirements Check

No P0 compatibility requirement is assigned to "future work" without a specific wave, gate, and owner phase.

All 19 P0 compatibility-related requirements mapped above have:
- A defined migration wave
- A defined gate
- A defined test layer
- A rollback strategy
- A specific owner phase

**Orphaned requirements: 0**

---

## Non-Compatibility P0 Requirements

P0 requirements from `REQUIREMENTS_TRACEABILITY.md` that are not migration-specific
(e.g., `SOV-PRD-001` desktop app, `SOV-AGT-001` agent registry) are tracked in the
architecture blueprint (`docs/sovereign/architecture/ARCHITECTURE_REQUIREMENTS_MAPPING.md`).
Those requirements are addressed in their respective implementation phases (Phases 3–18)
and do not require migration planning in Step 6.
