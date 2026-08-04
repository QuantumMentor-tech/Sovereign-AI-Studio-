# Sovereign AI Studio Documentation

> **Directory type:** Authoritative future-platform documentation
> **Created:** Phase 1, Step 3 — Sovereign AI Studio Vision Rebaseline
> **Status:** Phase 2 Step 8 complete — Engineering standards defined. Sovereign application implementation not started

---

## 1. Purpose of This Documentation Area

This directory contains the authoritative strategic documentation for the Sovereign AI Studio
platform. Documents here define what the future platform is intended to become, how it relates
to the existing ForgeMind Studio foundation, what principles guide its development, and which
decisions have been formally confirmed.

These documents govern all future Sovereign AI Studio phases. Before beginning any implementation
work, developers, agents, designers, and reviewers should read the documents in this directory to
understand the project's direction, constraints, and confirmed decisions.

This directory does not contain application code, runtime configuration, or executable components.
It contains product strategy, governance, and planning documentation only.

---

## 2. Relationship to ForgeMind Studio

**ForgeMind Studio remains fully preserved.**

ForgeMind Studio is the existing offline Python and PyTorch SLM toolkit. It is not being replaced
or discarded. It is the technical foundation from which Sovereign AI Studio will grow.

**NanoText-Core remains the scratch Transformer research engine.**

NanoText-Core is the internal model engine of ForgeMind Studio. It will continue to be identifiable
as the scratch-model research workflow — dataset preparation, custom BPE tokenizer, binary shards,
Transformer architecture, training, validation, checkpoints, local inference, and diagnostics.

**Sovereign AI Studio will integrate the legacy foundation — not replace it.**

In a future phase, Sovereign AI Studio will place a professional desktop application,
orchestration system, agent framework, memory system, tool system, and governance layer around
the preserved ForgeMind model-development foundation. That integration has not started yet.

**Legacy baseline documents remain under `docs/legacy/`.**

The audit, baseline freeze, compatibility contract, manifest, and checksums are preserved at:

```
docs/legacy/FORGEMIND_BASELINE_FREEZE.md
docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md
docs/legacy/FORGEMIND_BASELINE_MANIFEST.json
docs/legacy/FORGEMIND_BASELINE_CHECKSUMS.sha256
```

Those documents must not be modified. They are the permanent historical record of the ForgeMind
state before migration work began.

---

## 3. Current Development Status

| Milestone | Status |
|---|---|
| Phase 1 Step 1 — ForgeMind repository audit | Complete |
| Phase 1 Step 2 — Legacy baseline freeze and version tag | Complete |
| Phase 1 Step 3 — Sovereign AI Studio vision rebaseline | Complete |
| Phase 1 Step 4 — Product scope and success criteria | Complete |
| Phase 1 Step 5 — Master system architecture blueprint | Complete |
| Phase 1 Step 6 — Migration roadmap and compatibility contract | Complete |
| **Phase 1** | **Complete** |
| Phase 2 Step 7 — Monorepo directory skeleton | Complete |
| Phase 2 Step 8 — Coding standards and architecture conventions | **Complete** |
| Phase 2 Step 9 — AI agent instruction files | **Complete** |
| Phase 2 Step 10 — Configuration and environment management | **Complete** |
| Phase 2 Step 11 — Dependency strategy defined | **Complete** |
| Phase 2 Step 12 — Local bootstrap and foundation tests | **Complete** |
| **Phase 2** | **Complete** |
| Phase 3 Step 13 — Electron, React, TypeScript desktop foundation | **Complete** |
| Phase 3 Step 14 — Main navigation and workspace layout | **Complete** |
| Phase 3 Step 15 — Dark theme, design tokens, visual identity | Not started |
| Sovereign AI Studio application implementation | **Not started** |
| Desktop UI | **Not started** |
| Agent framework | **Not started** |
| External provider integration | **Not started** |
| Local model runtime | **Not started** |

The current repository contains ForgeMind Studio source code and legacy-preservation documentation.
No Sovereign AI Studio application code, UI components, agent framework, provider integrations,
or model runtimes exist yet.

---

## 4. Authoritative Documents

| Document | Purpose |
|---|---|
| [`SOVEREIGN_AI_STUDIO_VISION.md`](SOVEREIGN_AI_STUDIO_VISION.md) | Full platform vision, mission, strategy, and intended direction |
| [`PRODUCT_PRINCIPLES.md`](PRODUCT_PRINCIPLES.md) | Numbered product principles — required and forbidden behaviors |
| [`IDENTITY_AND_TERMINOLOGY.md`](IDENTITY_AND_TERMINOLOGY.md) | Official naming hierarchy and term definitions |
| [`STRATEGIC_CAPABILITY_MAP.md`](STRATEGIC_CAPABILITY_MAP.md) | Capability layers and profession map |
| [`DECISION_LEDGER.md`](DECISION_LEDGER.md) | Confirmed decisions and open questions |
| [`VISION_MANIFEST.json`](VISION_MANIFEST.json) | Machine-readable vision and status manifest |
| [`PRODUCT_SCOPE.md`](PRODUCT_SCOPE.md) | Official product scope, workflows, and boundaries |
| [`USER_PERSONAS_AND_JOBS.md`](USER_PERSONAS_AND_JOBS.md) | Target user personas and jobs to be done |
| [`MVP_AND_RELEASE_BOUNDARIES.md`](MVP_AND_RELEASE_BOUNDARIES.md) | Release stage entry/exit criteria and boundaries |
| [`SUCCESS_CRITERIA_AND_KPIS.md`](SUCCESS_CRITERIA_AND_KPIS.md) | Success criteria and release gates |
| [`NON_GOALS_AND_EXCLUSIONS.md`](NON_GOALS_AND_EXCLUSIONS.md) | Non-goals and explicitly excluded capabilities |
| [`REQUIREMENTS_TRACEABILITY.md`](REQUIREMENTS_TRACEABILITY.md) | Requirements traceability register (126 P0 requirements) |
| [`PRODUCT_SCOPE_MANIFEST.json`](PRODUCT_SCOPE_MANIFEST.json) | Machine-readable product scope manifest |
| [`IDENTITY_AND_TERMINOLOGY.md`](IDENTITY_AND_TERMINOLOGY.md) | Official naming, product identity, and term definitions |
| [`STRATEGIC_CAPABILITY_MAP.md`](STRATEGIC_CAPABILITY_MAP.md) | High-level capability layers and profession map |
| [`DECISION_LEDGER.md`](DECISION_LEDGER.md) | Confirmed decisions and open questions |
| [`VISION_MANIFEST.json`](VISION_MANIFEST.json) | Machine-readable vision and status manifest |

---

## 5. Documentation Authority Order

When a question arises about the Sovereign AI Studio direction, consult sources in this order:

1. **Approved project-owner decisions** — explicit written decisions take highest precedence
2. **Current Sovereign vision documents** (this directory)
3. **Legacy compatibility contract** — `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`
4. **Approved roadmap** — 18 phases, 110 steps, as recorded in `DECISION_LEDGER.md`
5. **Existing ForgeMind implementation** — the actual working source code
6. **Older exploratory notes** — any pre-formal documents, ideas, or drafts

> **Important:** Vision documents define the intended direction. They do not override existing
> compatibility guarantees without a formal migration process documented in Phase 1 Step 6.
> The `FORGEMIND_COMPATIBILITY_CONTRACT.md` remains binding on all work that touches ForgeMind
> formats, schemas, CLI commands, or data pipelines until a deliberate migration replaces it.

---

## 6. Next Planned Step

**Phase 3, Step 14: Main Navigation and Workspace Layout**

Step 14 will create the main navigation, sidebar, workspace panel, and routing foundation.

Phase 3 Step 13 is complete. Phase 3 Step 14 has not been started.

Step 12 will implement the approved development bootstrap — configuring the Node workspace
with pnpm, the Python backend with uv, toolchain version declarations, lockfiles,
developer setup documentation, and baseline Sovereign test infrastructure.

Phase 2 Step 11 is complete. Phase 2 Step 12 has not been started.

## 6. Migration Documents

See [`migration/README.md`](migration/README.md) for the complete migration plan index.

Key documents:
- [`migration/MASTER_MIGRATION_ROADMAP.md`](migration/MASTER_MIGRATION_ROADMAP.md)
- [`migration/COMPATIBILITY_CONTRACT.md`](migration/COMPATIBILITY_CONTRACT.md)
- [`migration/MIGRATION_MANIFEST.json`](migration/MIGRATION_MANIFEST.json)

## 5. Architecture Documents

See [`architecture/README.md`](architecture/README.md) for the complete architecture index.

Key documents:
- [`architecture/MASTER_SYSTEM_ARCHITECTURE.md`](architecture/MASTER_SYSTEM_ARCHITECTURE.md)
- [`architecture/adr/`](architecture/adr/) — 12 Architecture Decision Records
- [`architecture/ARCHITECTURE_MANIFEST.json`](architecture/ARCHITECTURE_MANIFEST.json)

## 7. Engineering Documents

See [`engineering/README.md`](engineering/README.md) for the Phase 2 engineering documentation index.

Key documents:
- [`engineering/MONOREPO_STRUCTURE.md`](engineering/MONOREPO_STRUCTURE.md) — Repository structure
- [`engineering/LEGACY_ROOT_TRANSITION_POLICY.md`](engineering/LEGACY_ROOT_TRANSITION_POLICY.md) — ForgeMind transition policy
- [`engineering/DEPENDENCY_DIRECTION_RULES.md`](engineering/DEPENDENCY_DIRECTION_RULES.md) — Import rules
- [`engineering/MONOREPO_MANIFEST.json`](engineering/MONOREPO_MANIFEST.json) — Machine-readable structure manifest
- [`engineering/CODING_STANDARDS.md`](engineering/CODING_STANDARDS.md) — Universal coding standards (Phase 2 Step 8)
- [`engineering/ARCHITECTURE_CONVENTIONS.md`](engineering/ARCHITECTURE_CONVENTIONS.md) — Architecture conventions (Phase 2 Step 8)
- [`engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md`](engineering/SECURITY_AND_PRIVACY_CODING_STANDARDS.md) — Security and privacy standards (Phase 2 Step 8)
- [`engineering/ENGINEERING_STANDARDS_MANIFEST.json`](engineering/ENGINEERING_STANDARDS_MANIFEST.json) — Machine-readable standards manifest (Phase 2 Step 8)
