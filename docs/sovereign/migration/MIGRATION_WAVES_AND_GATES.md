# Migration Waves and Gates

> **Status:** Confirmed for Phase 1 Step 6

---

## Gate Definitions

### Gate A — Entry Gate
Required before any wave begins:
- Approved source commit identified
- Working tree is clean
- Approved scope documented
- Baseline tests pass
- Risk review complete
- Rollback point defined

### Gate B — Implementation Gate
Required during wave work:
- Changes limited to declared wave scope
- Compatibility tests added for new behavior
- No unrelated refactoring
- Artifact safety verified (no overwrite)
- Security review complete for the wave scope

### Gate C — Validation Gate
Required before declaring a wave complete:
- Unit tests pass
- Integration tests pass (where applicable)
- Compatibility tests pass
- Golden-output tests pass (where applicable)
- Artifact round-trip tests pass (where applicable)
- Manual verification documented

### Gate D — Dual-Run Gate
Required before any legacy path is retired:
- Legacy path runs on approved test input
- New path runs on same input
- Outputs compared per category
- All unexplained differences investigated and resolved
- Comparison report reviewed and approved

### Gate E — Cutover Gate
Required before retiring the legacy path for a subsystem:
- Replacement is complete
- Compatibility target is met
- Rollback has been tested
- Documentation is complete
- Project owner has approved cutover

### Gate F — Deprecation Gate
Required before scheduling removal:
- Adoption period has passed
- No critical regressions reported
- Migration guidance is published
- Warning period is active
- Removal decision made and recorded

---

## Wave 0 — Baseline Preservation

**Owner:** Phase 1 Steps 1–6
**Status:** Complete

**Scope:**
- Repository audit (Step 1)
- Baseline freeze and Git tag (Step 2)
- Vision rebaseline (Step 3)
- Product scope and success criteria (Step 4)
- Architecture blueprint (Step 5)
- Migration roadmap and compatibility contract (Step 6)

**Gate:** Wave 0 is complete when Phase 1 Step 6 is approved.
**ForgeMind behavior changes:** None

---

## Wave 1 — Repository Governance Foundation

**Owner:** Phase 2 Steps 7–12
**Status:** Planned

**Scope:**
- Monorepo directory structure creation (no file moves yet)
- Development environment documentation
- Dependency strategy
- Coding standards
- AI agent instruction files
- Bootstrap configuration
- Baseline CI test infrastructure

**Gate A requirements:** Step 6 migration plan approved.
**Gate C requirements:** Monorepo structure exists; ForgeMind tests pass from original location.
**ForgeMind behavior changes:** None

---

## Wave 2 — Legacy Placement and Compatibility Harness

**Owner:** Phase 2
**Status:** Planned

**Scope:**
- Place ForgeMind source under approved legacy boundary (or reference it from original location)
- Preserve Git history
- Add compatibility test harness
- Establish import boundaries
- Establish artifact fixtures (known-good test artifacts)
- Establish golden CLI output snapshots

**Gate A:** Wave 1 complete; monorepo structure exists.
**Gate C:** ForgeMind tests pass from new location; CLI golden outputs captured.
**Gate D:** Not required for this wave (no legacy replacement yet).
**ForgeMind behavior changes:** None — source is placed or referenced; not rewritten.

---

## Wave 3 — Desktop Shell

**Owner:** Phase 3
**Status:** Planned

**Scope:**
- Electron main process skeleton
- Preload bridge skeleton
- React renderer skeleton
- Design system foundation
- Empty Model Lab placeholder
- No ForgeMind integration

**Gate A:** Wave 2 complete.
**Gate C:** Desktop launches on all three platforms; renderer has no Node access.
**ForgeMind behavior changes:** None

---

## Wave 4 — Local Backend Foundation

**Owner:** Phase 4
**Status:** Planned

**Scope:**
- Python backend process (FastAPI-compatible)
- Authenticated loopback communication
- Job management
- Cancellation tokens
- Health endpoints
- Audit store foundation
- SQLite schema foundation
- ForgeMind behind placeholder or read-only config adapter

**Gate A:** Wave 3 complete.
**Gate C:** Backend starts and stops cleanly; rejects unauthenticated requests; ForgeMind config readable through adapter.
**ForgeMind behavior changes:** Config reading only — no training or inference

---

## Wave 5 — Storage and Registry Foundation

**Owner:** Phase 5
**Status:** Planned

**Scope:**
- SQLite schema with versioned migrations
- Artifact registry (register paths without moving files)
- Dataset registry (register `data/` paths)
- Model registry (register model file paths)
- Checkpoint registry (register checkpoint paths)
- Legacy artifacts remain on disk unchanged

**Gate A:** Wave 4 complete.
**Gate C:** Artifact registry correctly references legacy paths; no files moved; migration tests pass.
**ForgeMind behavior changes:** None — files registered, not moved

---

## Wave 6 — Local Model Runtime

**Owner:** Phase 6
**Status:** Planned

**Scope:**
- Practical local model runtime (llama.cpp-compatible or similar)
- Model profile schema
- Hardware detection integration
- Streaming generation
- Cancellation

**NanoText-Core:** Remains separate. Not integrated in Wave 6.
**Gate C:** At least one local model loads and generates text through the new runtime adapter.
**ForgeMind behavior changes:** None

---

## Wave 7 — Provider Gateway

**Owner:** Phase 7
**Status:** Planned

**Scope:**
- Provider adapter interface
- At least one external provider adapter
- Policy enforcement for external calls
- Local-only mode enforcement

**ForgeMind behavior changes:** None

---

## Wave 8 — Sovereign Core and Tools

**Owner:** Phases 8–9
**Status:** Planned

**Scope:**
- Sovereign Core services (Intent Classifier, Planner, Policy Engine, Router, Executor, etc.)
- Tool registry and initial tools (file, terminal, Git)
- ForgeMind actions begin to be exposed as Sovereign jobs (read-only operations first)

**Gate C:** Policy engine blocks external calls in local-only mode; tool permission classes enforced.
**ForgeMind behavior changes:** ForgeMind operations accessible as Sovereign jobs; legacy path still available

---

## Wave 9 — Memory and Knowledge

**Owner:** Phase 10
**Status:** Planned

**Scope:**
- Memory services (conversation, long-term, project)
- Knowledge ingestion pipeline
- RAG retrieval

**Privacy rule:** No automatic ingestion of ForgeMind private data (corpus, shards, datasets).
**ForgeMind behavior changes:** None — ForgeMind data is not automatically consumed

---

## Wave 10 — Specialist MVP

**Owner:** Phase 11
**Status:** Planned

**Scope:**
- Six MVP specialist agents
- Agent benchmarks
- Platform controls (local-only, approval gates, task history, memory management)

**ForgeMind behavior changes:** None — ForgeMind adapter not yet integrated for specialist agents

---

## Wave 11 — Advanced Agents

**Owner:** Phases 12–13
**Status:** Planned

**Scope:**
- Additional specialist agents (design, media, restricted domain assistants)
- Plugin architecture
- MCP adapter

**ForgeMind behavior changes:** None

---

## Wave 12 — Teacher-Student Improvement

**Owner:** Phase 14
**Status:** Planned

**Scope:**
- Teacher-student comparison workflow
- Human dataset review
- LoRA/QLoRA preparation
- Distillation workflow
- Model evaluation and promotion

**ForgeMind dependency:** May consume approved ForgeMind-compatible datasets and checkpoint formats.
**Gate D required:** For any operation that reads ForgeMind artifacts through new path.

---

## Wave 13 — Full Model Lab Integration

**Owner:** Phase 15
**Status:** Planned

**Scope:**
- ForgeMind Compatibility Adapter implemented
- All nine conceptual adapters operational
- Model Lab API connects desktop to ForgeMind
- Training jobs, checkpoint jobs, inference jobs via Sovereign
- Desktop Model Lab UI
- Dual-run verification for every ForgeMind operation
- CLI coexistence confirmed

**Gate D required:** Every ForgeMind adapter must pass dual-run comparison.
**Gate E required:** For each subsystem cutover.
**ForgeMind CLI:** Remains available and unchanged throughout Wave 13.

---

## Wave 14 — Security and Hardening

**Owner:** Phases 16–17
**Status:** Planned

**Scope:**
- Complete threat model
- Prompt injection protections
- Data exfiltration protections
- Encrypted secrets hardening
- Accessibility audit
- Performance benchmarks
- All security and privacy gates

**ForgeMind:** Fix `torch.load()` `weights_only=True` in all adapter code.

---

## Wave 15 — Packaging and Release

**Owner:** Phase 18
**Status:** Planned

**Scope:**
- Installable packages for all three platforms
- Onboarding
- Complete documentation
- Final security and privacy review
- Version 1.0 release candidate

**ForgeMind:** Bundled in release package under legacy boundary.
