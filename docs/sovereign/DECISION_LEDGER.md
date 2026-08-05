# Sovereign AI Studio Decision Ledger

> **Document type:** Confirmed decision record and open question register
> **Status:** Active — updated each phase
> **Purpose:** Separate confirmed decisions from ideas, assumptions, and open questions

Decisions in this ledger are formally confirmed. They govern all future development work.
To revise a confirmed decision, the project owner must record a new decision with a
`Supersedes` field referencing the decision being replaced.

Open questions are recorded separately and must not be treated as confirmed decisions
until they are resolved and added to the confirmed section.

---

## Confirmed Decisions

---

### SOV-DEC-001

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-001 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The official name of the future platform is **Sovereign AI Studio**. |
| **Reason** | A single, unambiguous official name is required for all documentation, code, and communication. Exploratory alternative names (SovereignForge, AgentFoundry, OmniForge) are rejected. |
| **Impact** | All documentation, code comments, and user-facing content must use "Sovereign AI Studio" for the future platform. |
| **Source** | Project-owner direction, Phase 1 Step 3 |
| **Revisit condition** | Only if the project owner formally changes the product name. |

---

### SOV-DEC-002

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-002 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **ForgeMind Studio will be preserved** as the legacy SLM toolkit and future Sovereign Model Lab foundation. It is not deprecated, renamed, or discarded. |
| **Reason** | ForgeMind Studio contains a complete, tested, working SLM development pipeline. This work must not be lost. |
| **Impact** | ForgeMind source code, CLI behavior, config schemas, tokenizer formats, shard formats, and checkpoint schemas are protected. Changes require a formal migration process. |
| **Source** | Phase 1 Step 1 audit, Phase 1 Step 2 compatibility contract, Phase 1 Step 3 |
| **Revisit condition** | Only after a formal migration plan is approved and executed. |

---

### SOV-DEC-003

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-003 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **NanoText-Core remains the scratch Transformer research engine.** It is not renamed or merged with other components without a formal plan. |
| **Reason** | NanoText-Core is a identifiable technical asset — a complete scratch decoder-only Transformer with training, inference, and diagnostics. Its identity must be preserved. |
| **Impact** | NanoText-Core must remain identifiable in documentation, code, and architecture through all migration phases. |
| **Source** | Phase 1 Step 1 audit, Phase 1 Step 3 |
| **Revisit condition** | Only if a formal, approved migration plan replaces it with a documented equivalent. |

---

### SOV-DEC-004

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-004 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The primary future product form is a **cross-platform desktop application** targeting Windows, macOS, and Linux. |
| **Reason** | A desktop application provides the necessary local compute access, file system integration, and user experience for a local-first AI platform. |
| **Impact** | All UX design, architecture, and deployment work must target a desktop application as the primary form. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | If the project owner decides to change the primary product form (e.g., to a server-hosted tool or browser application). |

---

### SOV-DEC-005

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-005 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The existing **Python CLI remains a first-class interface** for developers, advanced users, Model Lab operations, automation, testing, diagnostics, and recovery. |
| **Reason** | The CLI is a proven, working interface for the ForgeMind pipeline. Removing it would make Model Lab operations, automation, and debugging significantly harder. |
| **Impact** | CLI commands must not be removed or broken. New Sovereign CLI commands may be added. CLI behavior is protected by the compatibility contract. |
| **Source** | Phase 1 Step 2 compatibility contract, Phase 1 Step 3 |
| **Revisit condition** | Only if specific CLI commands are formally deprecated with a migration guide. |

---

### SOV-DEC-006

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-006 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The platform is **local-first**. Local processing is the default. External services are opt-in and visible. A local-only mode must exist. |
| **Reason** | Local-first operation provides privacy, offline capability, responsiveness, and user control. |
| **Impact** | All routing decisions must default to local models. External provider use must be explicitly configured and visible. Local-only mode must be implemented and tested. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Never — this is a foundational product principle. Any reduction in local-first capability requires project-owner approval and a public statement. |

---

### SOV-DEC-007

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-007 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The initial project **does not require creating or operating a private datacenter**. Target hardware is personal computers, developer workstations, and consumer GPUs. |
| **Reason** | A datacenter requirement would exclude the vast majority of potential users and contradicts the local-first strategy. |
| **Impact** | Architecture and deployment plans must target consumer hardware. Datacenter-scale features are out of initial scope. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Only if the project explicitly expands scope to enterprise-scale deployments in a later phase. |

---

### SOV-DEC-008

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-008 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **External LLM providers are optional** — usable as teachers, reviewers, planners, and fallbacks, but never required for core platform operation. |
| **Reason** | Mandatory external provider dependency would undermine local-first operation, privacy, and offline capability. |
| **Impact** | No feature may require an external LLM provider to function. External providers must be configurable and replaceable without code changes. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Never for core operation. Optional provider-enhanced features may be added in later phases. |

---

### SOV-DEC-009

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-009 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **A single initial SLM will not be presented as an expert in every profession.** Specialist agents are required. |
| **Reason** | Claiming universal expertise for a small local model produces overconfident and unreliable results, and exposes users to harm in high-risk domains. |
| **Impact** | The specialist agent strategy (SOV-DEC-010) is required. No single-model-for-everything architecture is permitted. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Never — this is a foundational product principle. |

---

### SOV-DEC-010

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-010 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Specialist agents will be used.** Each specialist has bounded domain scope, specific tool permissions, relevant instructions, and evaluation criteria. |
| **Reason** | Bounded specialists provide more reliable, honest, and safe assistance than an unbounded general agent. |
| **Impact** | All agent implementations must define and enforce domain scope. Evaluation suites are required per specialist. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Specific specialist implementations may evolve, but the specialist strategy itself is confirmed. |

---

### SOV-DEC-011

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-011 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The **initial MVP specialist set contains six agents**: Sovereign Assistant, Sovereign Coder, Sovereign Writer, Sovereign Business, Sovereign Research, Sovereign Market. |
| **Reason** | These six domains cover the most common practical use cases for the target user groups identified in the vision. |
| **Impact** | Phase 1 Step 4 scope must include all six initial specialists. Additional specialists are out of initial MVP scope. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | If the project owner approves adding or removing initial specialists in Step 4. |

---

### SOV-DEC-012

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-012 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **User approval is required for risky external transfers, tool actions, and consequential agent operations.** Approval gates are mandatory, not optional. |
| **Reason** | Human authority over consequential actions is a core product principle. Removing approval gates without project-owner consent is forbidden. |
| **Impact** | All consequential actions must have approval gate implementations. Approval gates must be tested on every release. |
| **Source** | Phase 1 Step 3 product principles |
| **Revisit condition** | Specific approval gate workflows may be refined, but the requirement for approval on risky actions is permanent. |

---

### SOV-DEC-013

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-013 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Conversation data is not training data by default.** Explicit user opt-in and approval is required at every stage of the training data pipeline. |
| **Reason** | Using user data for model training without consent is a privacy violation and contrary to the human-control principle. |
| **Impact** | Training data pipelines must implement opt-in controls. The default state must be that no conversation data enters any training pipeline. |
| **Source** | Phase 1 Step 3 product principles |
| **Revisit condition** | Never — this is a foundational privacy principle. |

---

### SOV-DEC-014

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-014 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Model improvement must be governed, versioned, and reversible.** The teacher-student pipeline requires human approval at each stage. |
| **Reason** | Ungoverned model improvement can degrade quality, introduce bias, or cause harm without the user realizing it. |
| **Impact** | All model improvement workflows must include versioned datasets, evaluation gates, human approval steps, and rollback capability. |
| **Source** | Phase 1 Step 3 vision documents |
| **Revisit condition** | Individual workflow steps may be refined, but governance and reversibility are permanent requirements. |

---

### SOV-DEC-015

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-015 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **High-risk professional domains require mandatory human oversight.** High-risk domain agents must be restricted advisors — not autonomous actors. |
| **Reason** | AI errors in medical, legal, financial, and similar domains can cause significant real-world harm. Human oversight is a legal and ethical requirement. |
| **Impact** | High-risk domain agents must implement restricted advisor mode, display professional-review disclaimers, and enforce approval gates for all consequential actions. |
| **Source** | Phase 1 Step 3 product principles |
| **Revisit condition** | Never for the requirement of human oversight. Specific implementation details may evolve as the domains are designed. |

---

### SOV-DEC-016

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-016 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Development follows the **approved 18-phase, 110-step roadmap**. Steps are not skipped or combined without explicit project-owner approval. |
| **Reason** | A structured, step-by-step approach ensures each phase is completed and verified before the next begins, reducing integration risk and preserving quality. |
| **Impact** | No implementation work may proceed ahead of its scheduled phase and step without approval. Step completion must be verified before the next step begins. |
| **Source** | Phase 1 Step 3 governance requirements |
| **Revisit condition** | The project owner may approve roadmap adjustments, but the sequential completion requirement is permanent. |

---

### SOV-DEC-017

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-017 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Each implementation step must produce a **detailed, professional, testable, rollback-aware, and UI/UX-safe** output. |
| **Reason** | Quality and safety cannot be validated at the end of a project if individual steps are incomplete, untested, or opaque. |
| **Impact** | Every step must have defined outputs, verification commands, rollback options, and completion criteria. Steps are not complete until all criteria are met. |
| **Source** | Phase 1 governance requirements |
| **Revisit condition** | The quality bar for individual steps may be refined, but the requirement for testable, rollback-aware outputs is permanent. |

---

### SOV-DEC-018

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-018 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 1 Step 3 is documentation-only.** No application code, UI, agents, provider integrations, model changes, data changes, or dependency changes were made or permitted. |
| **Reason** | The vision rebaseline step must establish direction without implementing anything, so that the vision can be reviewed and corrected before implementation begins. |
| **Impact** | The Step 3 commit contains only documentation files. This fact is recorded in the manifest and decision ledger for future verification. |
| **Source** | Phase 1 Step 3 governance requirements |
| **Revisit condition** | This decision is historical — it records what Step 3 did. It cannot be retroactively changed. |

---

## Open Questions

The following questions are open. They must not be treated as confirmed decisions until
resolved and recorded above. Answers will be provided in later steps of the roadmap.

| ID | Question | Planned Resolution Step |
|---|---|---|
| OQ-001 | What is the confirmed desktop application framework? (Electron, Tauri, or other?) | Phase 1 Step 5 — Master System Architecture Blueprint |
| OQ-002 | What is the confirmed transport mechanism between the desktop frontend and the Python backend? | Phase 1 Step 5 |
| OQ-003 | Which specific local model runtimes will be supported? (llama.cpp, Ollama, MLX, or other?) | Phase 1 Step 5 |
| OQ-004 | Which external LLM providers will be supported in the initial release? | Phase 1 Step 4 / Step 5 |
| OQ-005 | What is the confirmed database and vector-search implementation for knowledge and memory? | Phase 1 Step 5 |
| OQ-006 | What is the confirmed plugin protocol? (MCP or proprietary or other?) | Phase 1 Step 5 |
| OQ-007 | What is the confirmed licensing model for Sovereign AI Studio? | Future business decision |
| OQ-008 | What is the confirmed commercial distribution model? | Future business decision |
| OQ-009 | What is the confirmed telemetry policy? (Likely no telemetry by default.) | Phase 1 Step 4 |
| OQ-010 | What is the approved final public tagline? (Working line: "Local Intelligence. Specialist Agents. Human Control.") | Project-owner marketing review |
| OQ-011 | What is the confirmed model download policy for practical local models? | Phase 1 Step 5 |
| OQ-012 | What are the confirmed minimum hardware requirements? | Phase 1 Step 4 / Step 5 |
| OQ-013 | What are the confirmed accessibility targets? (WCAG level, screen reader support, etc.) | Phase 1 Step 4 |
| OQ-014 | What are the confirmed quantitative MVP success criteria? | Phase 1 Step 4 |
| OQ-015 | What is the confirmed encryption approach for local storage and memory? | Phase 1 Step 5 |
| OQ-016 | What is the confirmed backup and recovery strategy? | Phase 1 Step 5 |
| OQ-017 | What are the confirmed initial supported quantization formats? | Phase 1 Step 5 |
| OQ-018 | What is the confirmed approach for handling model downloads and updates securely? | Phase 1 Step 5 |

---

### SOV-DEC-019

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-019 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The internal alpha is targeted at **Phase 10, Step 63**. |
| **Reason** | Phases 2–9 are required to establish architecture, foundation, and platform infrastructure before an alpha can be declared. |
| **Impact** | No alpha declaration may occur before Step 63 criteria are met. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | If the roadmap is restructured with project-owner approval. |

---

### SOV-DEC-020

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-020 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The first practical MVP is targeted at **Phase 11, Step 70**. |
| **Reason** | The MVP requires all six specialist agents and full platform controls operational. |
| **Impact** | MVP declaration is blocked until all six agents pass their provisional benchmarks. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | If the roadmap is restructured with project-owner approval. |

---

### SOV-DEC-021

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-021 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The MVP includes all six specialist agents: Sovereign Assistant, Coder, Writer, Business, Research, and Market. |
| **Reason** | These six domains cover the primary use cases for the initial target user groups. |
| **Impact** | All six agents must be operational and pass provisional benchmarks before MVP can be declared. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Only if the project owner approves a scope change to the initial specialist set. |

---

### SOV-DEC-022

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-022 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | The MVP does not include unrestricted autonomous execution. All consequential actions require user approval. |
| **Reason** | Human authority over consequential actions is a foundational product principle. |
| **Impact** | All MVP agents must implement approval gates for consequential actions. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never — this is a permanent foundational principle. |

---

### SOV-DEC-023

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-023 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | High-risk agents (finance, legal, healthcare, cybersecurity) remain restricted copilots or advisors requiring human supervision at all release stages. |
| **Reason** | Autonomous AI decisions in these domains can cause significant real-world harm. |
| **Impact** | High-risk agents must implement restricted advisor mode, display professional-review disclaimers, and enforce approval gates. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never for the human oversight requirement. Specific implementation may evolve. |

---

### SOV-DEC-024

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-024 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Version 1.0 does not require a proprietary frontier LLM developed by this project. |
| **Reason** | Building a frontier LLM requires years of additional research, compute, and data investment beyond the initial scope. |
| **Impact** | No frontier LLM development is planned in the 18-phase roadmap. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Only with a fundamental product pivot and project-owner decision. |

---

### SOV-DEC-025

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-025 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Version 1.0 does not require datacenter infrastructure. |
| **Reason** | The platform targets personal computers and developer workstations. |
| **Impact** | All architecture and deployment must target consumer-scale hardware. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Only with an explicit enterprise expansion decision. |

---

### SOV-DEC-026

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-026 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | A mandatory cloud account is not required for any core Sovereign AI Studio functionality. |
| **Reason** | Mandatory cloud accounts undermine local-first operation and are a barrier to privacy-conscious users. |
| **Impact** | Every core feature must function without a cloud account. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never — this is a permanent product principle. |

---

### SOV-DEC-027

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-027 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Local-only mode is a required product capability at alpha and all later stages. |
| **Reason** | Local-only mode is essential for privacy-conscious users and for verifying that no data leaves the machine. |
| **Impact** | Local-only mode must be implemented, tested, and verified at alpha and every subsequent release. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never — local-only mode is a foundational capability. |

---

### SOV-DEC-028

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-028 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Unapproved external data transfer blocks release at all stages. |
| **Reason** | Uncontrolled data transfer is a critical privacy violation and a fundamental breach of the local-first strategy. |
| **Impact** | Privacy gate tests confirming zero unapproved external transfer are mandatory at every release stage. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never — this is a critical privacy gate. |

---

### SOV-DEC-029

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-029 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Critical data-loss or security defects block release at all stages. |
| **Reason** | User trust and data integrity are non-negotiable. |
| **Impact** | Zero critical data-loss and zero unresolved critical security findings are hard gates. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Never. |

---

### SOV-DEC-030

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-030 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Success must be measured using release gates, benchmarks, tests, and user-value indicators. Vanity metrics are not release gates. |
| **Reason** | Objective, verifiable criteria are required to ensure claims match actual capability. |
| **Impact** | Every success criterion must be specific, measurable, and assigned to a verification method. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | Individual metrics may be refined, but the requirement for objective measurement is permanent. |

---

### SOV-DEC-031

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-031 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Final hardware-specific performance targets are deferred to dedicated benchmarking phases. Performance measurement categories are defined in Step 4 but thresholds are not set. |
| **Reason** | Setting thresholds without hardware baseline data produces arbitrary and potentially misleading targets. |
| **Impact** | Performance measurement categories are defined. Thresholds will be established during benchmarking phases (Phase 9 and later). |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | When benchmarking data is available in later phases. |

---

### SOV-DEC-032

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-032 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Product scope changes require written impact review and project-owner approval. |
| **Reason** | Uncontrolled scope changes create quality, schedule, and compatibility risks. |
| **Impact** | All P0 requirement changes, release-stage changes, and non-goal removals require the formal scope-change process. |
| **Source** | Phase 1 Step 4 |
| **Revisit condition** | The scope-change process itself may be refined, but the requirement for formal approval is permanent. |

---

### SOV-DEC-033

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-033 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Desktop framework: **Electron + React + TypeScript + Vite**. See ADR-001. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Electron security model fundamentally broken, or project owner approves migration to Tauri. |

---

### SOV-DEC-034

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-034 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Local AI backend: **Python + FastAPI-compatible + Uvicorn**. See ADR-002. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Python becomes unsuitable; compelling alternative with better AI ecosystem emerges. |

---

### SOV-DEC-035

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-035 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Backend binds to **loopback only (127.0.0.1)**. No configuration option changes this to 0.0.0.0. See ADR-012. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-036

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-036 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Renderer runs with **context isolation enabled and Node integration disabled**. The renderer never has direct Node.js access. See ADR-001. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-037

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-037 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | All renderer-to-backend communication goes through a **typed preload bridge**. The renderer never communicates directly with the Python backend. See ADR-003. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-038

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-038 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Electron main owns backend process lifecycle** and holds the session authentication token. The renderer never receives the token. See ADR-003. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-039

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-039 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Local database: **SQLite with versioned migrations, WAL mode, and foreign key enforcement**. See ADR-004. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Application requires multi-user or server-side sync; SQLite write bottleneck confirmed. |

---

### SOV-DEC-040

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-040 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Provider-neutral model runtime adapter interface**. Agents never depend on specific runtimes. See ADR-005. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | A new model format emerges that cannot adapt to the existing interface. |

---

### SOV-DEC-041

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-041 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Sovereign Core is decomposed into replaceable services** (Intake, Classifier, Planner, Policy Engine, Router, Confidence Evaluator, Executor, Validator, Recovery Manager, Audit Recorder). See ADR-006. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Service decomposition creates unacceptable overhead for simple requests. |

---

### SOV-DEC-042

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-042 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Versioned declarative agent manifests** define agent behavior. Agents are not monolithic classes. See ADR-006. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Manifest format becomes insufficient for agent complexity. |

---

### SOV-DEC-043

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-043 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Tool sandbox with per-permission-class isolated workers**. Nine permission classes defined. See ADR-007. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Container isolation becomes available without installer complexity on all target platforms. |

---

### SOV-DEC-044

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-044 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **User-controlled memory with explicit opt-in for persistence**. Replaceable vector store adapter. Local embeddings by default. See ADR-008. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Local vector performance is insufficient for realistic knowledge collections. |

---

### SOV-DEC-045

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-045 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Secrets stored in OS credential manager**. Never in SQLite, never in renderer, never in logs. Encrypted fallback only when OS manager unavailable. See ADR-009. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | OS credential manager API changes; security audit finds fallback weakness. |

---

### SOV-DEC-046

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-046 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Capability-manifest plugins** with isolated workers. **MCP as a controlled optional integration**, not an automatically trusted channel. No public marketplace required for v1.0. See ADR-010. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Plugin security standard emerges; marketplace becomes a product priority. |

---

### SOV-DEC-047

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-047 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **ForgeMind Studio integrated via compatibility adapter** — wrap rather than rewrite. No ForgeMind source file is modified. See ADR-011. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Formal migration plan is approved and executed (Phase 1 Step 6 and later). |

---

### SOV-DEC-048

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-048 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No direct renderer access to secrets or backend**. The renderer is the least-trusted process. Provider secrets never cross the renderer boundary. See ADR-003, ADR-009. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-049

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-049 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No mandatory cloud vector database**. Local-first retrieval with replaceable adapter. See ADR-008. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Local performance is insufficient and user approves external vector service. |

---

### SOV-DEC-050

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-050 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No public plugin marketplace in version 1.0**. Plugins are local-install only. See ADR-010. |
| **Source** | Phase 1 Step 5 |
| **Revisit condition** | Marketplace becomes a product priority in a future phase with separate governance. |

---

### SOV-DEC-051

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-051 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | Migration uses **incremental wave-by-wave strategy** — not a big-bang rewrite. See ADR-MIG-001. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Never — incremental migration is a permanent safety requirement. |

---

### SOV-DEC-052

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-052 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Adapter-first integration** — ForgeMind modules are wrapped before any rewrite. See ADR-MIG-002. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | If a specific module is technically incompatible with the adapter pattern, a targeted rewrite may be planned with separate approval. |

---

### SOV-DEC-053

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-053 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Legacy CLI coexistence** — ForgeMind CLI remains functional and semantically unchanged throughout migration. See ADR-MIG-006. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Only after a verified Sovereign CLI covers all ForgeMind CLI commands and the support period elapses. |

---

### SOV-DEC-054

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-054 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Artifact immutability** — existing tokenizers, shards, checkpoints, and datasets are never overwritten during migration. See ADR-MIG-007. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Never. If conversion is needed, it creates a new artifact at a new path. |

---

### SOV-DEC-055

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-055 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Registration before relocation** — artifact file paths are registered in the database without moving files. See ADR-MIG-008. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | If a specific artifact type benefits from database storage, a targeted migration may be planned with approval. |

---

### SOV-DEC-056

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-056 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Versioned schemas** — every subsystem maintains its own version number. A single platform version does not cover all subsystems. See ADR-MIG-004. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | If versioning creates confusion, a subset may be consolidated with project-owner approval. |

---

### SOV-DEC-057

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-057 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dual-run before cutover** — both legacy and new paths must run on the same input and produce equivalent results before any subsystem retires the legacy path. See ADR-MIG-003. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | For stochastic outputs, tolerance thresholds replace exact-match requirement. |

---

### SOV-DEC-058

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-058 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Feature flags during migration** control mode selection (legacy / adapter / native). Default is `"legacy"` for all subsystems. Flags must have documented owners and expiration criteria. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Flags that outlive their expiration criteria are architectural debt and must be resolved. |

---

### SOV-DEC-059

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-059 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Rollback required for every migration wave.** Every wave defines a Git reference rollback point, artifact preservation method, and a tested non-destructive restoration procedure. See ADR-MIG-005. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Documentation-only waves with no rollback risk may document "not applicable" with justification. |

---

### SOV-DEC-060

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-060 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No automatic artifact conversion** — no startup-time conversion, no silent migration, no background format upgrade without backup, version detection, validation, user approval, conversion report, and rollback path. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Never. |

---

### SOV-DEC-061

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-061 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No early legacy removal** — ForgeMind components may only be removed after: replacement verified, compatibility gates passed, adoption period complete, rollback period complete, project owner approves. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | Never — removal is the final action, requiring each prerequisite. |

---

### SOV-DEC-062

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-062 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Database introduction without immediate artifact relocation.** SQLite registers artifact paths; files remain on filesystem at original locations until explicitly migrated with approval. See ADR-MIG-008. |
| **Source** | Phase 1 Step 6 |
| **Revisit condition** | If database and filesystem diverge due to manual file moves, the registry rebuild procedure resolves them. |

---

### SOV-DEC-063

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-063 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Separate subsystem versions** — tokenizer format, checkpoint schema, shard format, config schema, API contracts, and database schema each have independent version numbers. |
| **Source** | Phase 1 Step 6 |

---

### SOV-DEC-064

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-064 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Project-owner approval required for breaking changes** (C3) to any compatibility surface. Breaking changes require version bump, migration utility, backup, documentation, compatibility tests, and written approval. |
| **Source** | Phase 1 Step 6 |

---

### SOV-DEC-065

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-065 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Project-owner approval required for legacy removal** (C6). No legacy component may be marked as removed without explicit written project-owner approval after all prerequisites are met. |
| **Source** | Phase 1 Step 6 |

---

### SOV-DEC-066

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-066 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Monorepo directory skeleton created before applications.** Directory and ownership boundaries are established first; applications, services, and packages are implemented in later phases. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-067

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-067 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **ForgeMind remains at the repository root during Phase 2 Step 7.** Moving ForgeMind requires compatibility harness, import protection, CLI validation, and a dedicated approved step. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-068

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-068 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`legacy/forgemind/` is reserved but contains no copied ForgeMind source.** A README placeholder documents the boundary and the requirements for a future controlled migration. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-069

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-069 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Empty directories are represented by meaningful README files**, not by `.gitkeep` files. Every reserved directory contains a document explaining its purpose, status, owner phase, allowed content, and forbidden content. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-070

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-070 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Workspace and dependency tooling are deferred to Phase 2 Step 8.** No `pnpm-workspace.yaml`, root `package.json`, TypeScript configurations, or Python workspace configurations are added in Step 7. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-071

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-071 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`apps/desktop/` is the approved future desktop application location** (Electron + React + TypeScript). Owner phase: Phase 3. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-072

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-072 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`services/sovereign-backend/` is the approved future Python backend location.** Python namespace `sovereign` is reserved. Owner phase: Phase 4. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-073

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-073 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Shared IPC and API contracts live under `packages/contracts/`** (`@sovereign/contracts`). Owner phase: Phase 3. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-074

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-074 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **UI design-system assets live under `packages/design-system/`** (`@sovereign/design-system`). Owner phase: Phase 3. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-075

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-075 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Agent definitions live under `packages/agent-manifests/`** (`@sovereign/agent-manifests`). Owner phase: Phase 6. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-076

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-076 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Cross-system tests live under root `tests/`.** Package-specific, application-specific, and service-specific tests remain co-located with their owners. ForgeMind tests remain at repository root `tests/`. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-077

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-077 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **New Sovereign code must not import ForgeMind internals directly without an approved adapter boundary.** This applies even while ForgeMind source is at the repository root. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-078

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-078 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **No duplicate ForgeMind source is permitted at any time.** There must be only one active ForgeMind codebase. Copying, symlinking, or junctioning ForgeMind source is prohibited. |
| **Source** | Phase 2 Step 7 |

---

### SOV-DEC-079

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-079 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Coding standards are defined before implementation.** All languages, layers, and subsystems must follow the standards in `CODING_STANDARDS.md` and the domain-specific standards documents from Phase 2 Step 8. |
| **Source** | Phase 2 Step 8 |
| **Revisit condition** | Standards documents may be updated via the documented change management process. |

---

### SOV-DEC-080

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-080 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Python minimum version is 3.10.** Type hints are required on all public functions and classes. `from __future__ import annotations` is used where needed for forward references. |
| **Source** | Phase 2 Step 8 — `PYTHON_ENGINEERING_STANDARDS.md` |
| **Revisit condition** | If Python 3.10 becomes unsupported or a required library drops support. |

---

### SOV-DEC-081

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-081 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Bare `except:` clauses are prohibited in all Python code.** All exception handling must catch specific exception types. Exceptions may not be silently swallowed with `pass`. |
| **Source** | Phase 2 Step 8 — `PYTHON_ENGINEERING_STANDARDS.md` |
| **Revisit condition** | Never — this is a permanent code quality requirement. |

---

### SOV-DEC-082

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-082 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`torch.load()` must always use `weights_only=True`.** Unsafe checkpoint deserialization is forbidden without explicit documented justification and project-owner approval. |
| **Source** | Phase 2 Step 8 — `PYTHON_ENGINEERING_STANDARDS.md`, `SECURITY_AND_PRIVACY_CODING_STANDARDS.md` |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-083

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-083 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **TypeScript strict mode is required** (`strict: true` in tsconfig). `any` is forbidden without documented justification. Exhaustive union handling via `never` is required. |
| **Source** | Phase 2 Step 8 — `TYPESCRIPT_REACT_ELECTRON_STANDARDS.md` |
| **Revisit condition** | Never for strict mode requirement. Individual rules may be refined. |

---

### SOV-DEC-084

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-084 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Electron renderer `nodeIntegration` must remain disabled** and `contextIsolation` must remain enabled at all times. These security settings may not be disabled even in development. |
| **Source** | Phase 2 Step 8 — `TYPESCRIPT_REACT_ELECTRON_STANDARDS.md` |
| **Revisit condition** | Never — this is a permanent security requirement (also confirmed in SOV-DEC-036). |

---

### SOV-DEC-085

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-085 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **IPC channel names must be static string literals.** Dynamic `ipcRenderer.send` calls with variable channel names are forbidden. All allowed channels must be declared in the preload bridge. |
| **Source** | Phase 2 Step 8 — `TYPESCRIPT_REACT_ELECTRON_STANDARDS.md`, `API_IPC_AND_CONTRACT_STANDARDS.md` |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-086

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-086 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **All API and IPC contracts are versioned.** Every contract includes a `schema_version` field. Breaking changes require a version bump, migration guide, and project-owner approval. |
| **Source** | Phase 2 Step 8 — `API_IPC_AND_CONTRACT_STANDARDS.md` |
| **Revisit condition** | Individual versioning schemes may be refined; the requirement for versioning is permanent. |

---

### SOV-DEC-087

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-087 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Structured logging is required.** Log entries must be structured (JSON-compatible) with severity, timestamp, correlation ID, and component. Secrets must never appear in log messages. |
| **Source** | Phase 2 Step 8 — `ERROR_LOGGING_AND_OBSERVABILITY_STANDARDS.md` |
| **Revisit condition** | Log format details may be refined; the no-secrets and structured-format requirements are permanent. |

---

### SOV-DEC-088

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-088 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Parameterized queries are required for all SQL.** String-concatenated or string-formatted SQL queries are forbidden throughout the codebase. |
| **Source** | Phase 2 Step 8 — `DATABASE_AND_MIGRATION_STANDARDS.md`, `SECURITY_AND_PRIVACY_CODING_STANDARDS.md` |
| **Revisit condition** | Never — this is a permanent security requirement. |

---

### SOV-DEC-089

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-089 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every database schema must have a tracked version.** Schema migrations must be wrapped in transactions. Destructive migrations require a pre-migration backup before execution. |
| **Source** | Phase 2 Step 8 — `DATABASE_AND_MIGRATION_STANDARDS.md` |
| **Revisit condition** | Never — versioned schemas and transactional migrations are permanent requirements. |

---

### SOV-DEC-090

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-090 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every agent must have a versioned manifest.** Agents may not expand their own tool permissions at runtime. Agent isolation means agents receive only the declared context, memory, and tools for their manifest. |
| **Source** | Phase 2 Step 8 — `MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md` |
| **Revisit condition** | Manifest format may be extended; the versioning and isolation requirements are permanent. |

---

### SOV-DEC-091

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-091 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every tool must have a versioned manifest with declared permissions.** Every tool execution must create an audit event. Workspace scope must be enforced before every filesystem operation. |
| **Source** | Phase 2 Step 8 — `MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md` |
| **Revisit condition** | Tool manifest format may be extended; audit and scope requirements are permanent. |

---

### SOV-DEC-092

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-092 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Provider SDK code must remain isolated inside adapters.** Provider credentials must never be logged. All provider calls must be blocked in local-only mode. |
| **Source** | Phase 2 Step 8 — `MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md` |
| **Revisit condition** | Never — adapter isolation and local-only enforcement are permanent requirements. |

---

### SOV-DEC-093

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-093 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Tests must not be deleted or weakened to make a change pass.** Every bug fix requires a regression test. Security boundary code requires comprehensive test coverage. |
| **Source** | Phase 2 Step 8 — `TESTING_AND_QUALITY_STANDARDS.md` |
| **Revisit condition** | Never — the no-deletion-of-tests rule is a permanent quality requirement. |

---

### SOV-DEC-094

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-094 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **WCAG 2.2 AA is the accessibility target for all primary workflows.** Focus indicators must always be visible. Keyboard navigation is required for all interactions. Dark mode completeness is required (dark theme is primary). |
| **Source** | Phase 2 Step 8 — `UI_UX_IMPLEMENTATION_STANDARDS.md` |
| **Revisit condition** | Specific accessibility targets may be elevated in later phases; the minimum target is permanent. |

---

### SOV-DEC-095

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-095 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dependency approval is required before adding new packages.** License compatibility must be verified. Circular dependencies are forbidden at every level. Pinned versions are required. |
| **Source** | Phase 2 Step 8 — `DEPENDENCY_AND_PACKAGE_STANDARDS.md` |
| **Revisit condition** | Approval process details may be refined; the requirement for approval and license verification is permanent. |

---

### SOV-DEC-096

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-096 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every public function and class must have a docstring.** Comments explain WHY, not WHAT. Every TODO must include an owner, reason, risk level, and exit condition. |
| **Source** | Phase 2 Step 8 — `DOCUMENTATION_AND_CHANGE_MANAGEMENT.md` |
| **Revisit condition** | Documentation format details may be refined; the requirement for docstrings and structured TODOs is permanent. |

---

### SOV-DEC-097

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-097 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every implementation step requires a completion report.** AI agents may not self-approve their own work as production-ready. High-risk changes require an independent reviewer. |
| **Source** | Phase 2 Step 8 — `CODE_REVIEW_AND_COMPLETION_REPORT_STANDARD.md` |
| **Revisit condition** | Review process details may be refined; the requirement for completion reports and independent review is permanent. |

---

### SOV-DEC-098

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-098 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 2 Step 8 is documentation-only.** No source code, tests, lint configuration, formatter configuration, type-checker configuration, test framework configuration, workspace manager, package manager, git hooks, or CI configuration was created or modified. |
| **Source** | Phase 2 Step 8 |
| **Revisit condition** | This decision is historical — it records what Step 8 did. It cannot be retroactively changed. |

---

### SOV-DEC-099

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-099 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`AGENTS.md` at the repository root is the universal AI coding agent authority.** All coding agents must read it before any repository work. It supersedes all provider compatibility files. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | If the instruction file is renamed, all references must be updated simultaneously. |

---

### SOV-DEC-100

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-100 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Provider compatibility files (`CLAUDE.md`, `CODEX.md`, `GEMINI.md`) may not override `AGENTS.md`.** They are concise entry points that direct agents to the root instructions. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — provider files are permanently subordinate to AGENTS.md. |

---

### SOV-DEC-101

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-101 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Claude, Codex, and Gemini compatibility files are concise.** They must not duplicate the complete engineering manual. They must link to detailed documents and state that AGENTS.md remains authoritative. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Files may be updated as new provider families are added. |

---

### SOV-DEC-102

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-102 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Detailed agent procedures live under `docs/sovereign/engineering/ai-agents/`.** Root instruction files remain concise. Detailed protocols, templates, and manifests are in the subdirectory. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Structure may be reorganized only if all links are updated. |

---

### SOV-DEC-103

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-103 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Future directory-specific agent instruction files may only strengthen root rules.** They may not weaken security, privacy, architecture, testing, or compatibility requirements. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never for the strengthening-only rule. |

---

### SOV-DEC-104

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-104 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Implementers and reviewers have separate roles.** The same agent that implemented a change must not serve as its independent reviewer for high-risk changes. Self-review does not satisfy the independent review requirement. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — role separation is a permanent quality requirement. |

---

### SOV-DEC-105

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-105 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Review agents begin in read-only mode.** A reviewer must produce findings first. Only after the project owner explicitly requests it may the reviewer implement fixes. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — read-only start is a permanent review protocol rule. |

---

### SOV-DEC-106

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-106 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Multiple agents may not edit the same branch simultaneously.** Concurrent work requires separate branches or worktrees. Conflicts must be resolved by the project owner. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — simultaneous branch editing creates unresolvable conflicts. |

---

### SOV-DEC-107

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-107 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every coding agent must inspect the repository before editing.** Reading Git state, branch, target files, and running baseline tests before any change is mandatory. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — inspect-before-edit is a permanent safety requirement. |

---

### SOV-DEC-108

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-108 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every implementation agent must run baseline tests before making changes.** The baseline result, including all pre-existing failures by name, must be recorded in the completion report. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — baseline recording is a permanent quality gate. |

---

### SOV-DEC-109

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-109 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every coding agent must identify protected systems before editing.** ForgeMind source, tests, configuration, data, and legacy documents are protected and must not be modified without explicit approval. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Protected systems list may be extended. Removing a system from protection requires project-owner approval. |

---

### SOV-DEC-110

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-110 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every implementation agent must produce a completion report.** An undocumented step is not a complete step. The report template is at `docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md`. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Template content may be refined. The requirement for a report is permanent. |

---

### SOV-DEC-111

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-111 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **UI changes require screenshots and visual verification.** Before-and-after screenshots at standard viewport sizes are required for any visible UI change. A UI review without screenshots is incomplete. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Viewport size requirements may be updated. The screenshot requirement is permanent. |

---

### SOV-DEC-112

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-112 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **High-risk changes require independent review.** Security controls, trust boundaries, API contracts, migration changes, and release candidates require an independent reviewer who was not the primary implementer. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Risk classification criteria may be refined. The independent review requirement for high-risk changes is permanent. |

---

### SOV-DEC-113

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-113 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Remote pushes require explicit project-owner approval.** No agent may push to a remote branch or tag without a clear written authorization in the current session. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — remote push authorization is a permanent governance requirement. |

---

### SOV-DEC-114

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-114 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **External AI calls from repository work require explicit approval.** No agent may call Claude, Codex, Gemini, or another external model API from within a repository task without explicit project-owner authorization. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — external AI call authorization is a permanent governance requirement. |

---

### SOV-DEC-115

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-115 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Agents may not begin the next roadmap step automatically.** Step transitions require an explicit project-owner instruction. Preparing scaffolding for the next step counts as beginning it. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — step-boundary enforcement is a permanent governance requirement. |

---

### SOV-DEC-116

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-116 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Repository documentation, not chat-session memory, is authoritative.** Agents must derive project context from committed files, not from prior conversational history. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — repository evidence as authority is a fundamental operating rule. |

---

### SOV-DEC-117

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-117 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Existing repository evidence overrides agent assumptions.** When repository state contradicts an agent's assumption, the repository state is correct. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | Never — this is a fundamental operating rule. |

---

### SOV-DEC-118

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-118 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 2 Step 9 creates AI agent instructions but does not configure an AI coding platform.** No coding-agent service, Git hook, CI workflow, or automated enforcement mechanism was configured. Instructions are enforced through human review and agent protocol compliance. |
| **Source** | Phase 2 Step 9 |
| **Revisit condition** | This decision is historical — it records what Step 9 did. It cannot be retroactively changed. |

---

### SOV-DEC-119

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-119 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **All Sovereign-owned environment variables use the `SOVEREIGN_` prefix.** No Sovereign variable may be defined without this prefix. Provider SDK variables are isolated separately. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — the prefix is a permanent namespace convention. |

---

### SOV-DEC-120

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-120 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Supported environment profiles are `development`, `test`, and `production`.** No staging or CI profile is created in Step 10. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | New profiles may be proposed in later phases with project-owner approval. |

---

### SOV-DEC-121

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-121 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`local_only` defaults to `true`.** This is a security invariant that cannot be weakened through environment variables or local overrides. User may explicitly opt in through the application settings panel. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — local-only default is a permanent privacy requirement. |

---

### SOV-DEC-122

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-122 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`network_enabled` defaults to `false`.** External provider calls, model downloads, and outbound transfers are blocked until the user explicitly enables network access. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — network-disabled default is a permanent privacy requirement. |

---

### SOV-DEC-123

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-123 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`telemetry_enabled` defaults to `false`.** No telemetry collection in any configuration without explicit user opt-in. No telemetry infrastructure exists at Step 10. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — no-telemetry default is a permanent privacy principle. |

---

### SOV-DEC-124

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-124 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Backend binding defaults to `127.0.0.1` (loopback only).** Public binding (`0.0.0.0` or `::`) is a security invariant — never permitted in tracked profiles. Changing this requires a separately approved architecture decision. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never for the loopback default. See ADR-012. |

---

### SOV-DEC-125

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-125 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Backend port defaults to `0` (ephemeral).** The OS assigns the port at runtime. Fixed ports may be used in development only when explicitly configured. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | A specific fixed port may be adopted in later phases if justified. |

---

### SOV-DEC-126

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-126 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`auto_download_models` defaults to `false`.** Automatic model downloads require explicit user approval and `network_enabled: true`. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — automatic model downloads without approval are prohibited. |

---

### SOV-DEC-127

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-127 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`auto_apply_migrations` defaults to `false`.** Automatic destructive database migrations require explicit user approval. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — autonomous destructive actions are permanently prohibited. |

---

### SOV-DEC-128

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-128 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`unsigned_plugins_allowed` defaults to `false`.** Loading unsigned plugins is a security invariant that cannot be overridden through ordinary configuration. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — unsigned plugin loading is permanently disallowed in tracked profiles. |

---

### SOV-DEC-129

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-129 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Tracked profiles contain no secrets.** Secrets must never appear in any tracked configuration file, documentation, test, log, or Git history. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — this is a permanent security and privacy requirement. |

---

### SOV-DEC-130

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-130 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Real `.env` files remain local and ignored.** `.env`, `.env.local`, `.env.development`, `.env.production`, `.env.test`, and `.env.*.local` are ignored by `.gitignore` and must never be committed. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — real environment files must never be tracked. |

---

### SOV-DEC-131

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-131 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`.env.example` and `.env.test.example` contain no provider credentials.** These tracked safe templates must never contain API keys, tokens, or passwords. Provider credential variable names will be defined when provider integrations are implemented. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — tracked example files must never contain secrets. |

---

### SOV-DEC-132

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-132 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Machine-local overrides use `config/local.json`, which is ignored by Git.** The tracked example is `config/local.example.json`. Real local overrides must not be committed. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Override file path may change in a later phase with documentation update. |

---

### SOV-DEC-133

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-133 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Configuration schemas reject unknown properties (`additionalProperties: false`).** Unknown keys in profiles are rejected, not silently ignored. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | May be relaxed to warning-only during early development if needed, with approval. |

---

### SOV-DEC-134

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-134 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Invalid explicit values fail rather than silently falling back.** When a user explicitly sets an environment variable to an invalid value, the runtime loader must report an error and abort. No silent default substitution. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never — silent fallback conceals misconfiguration. |

---

### SOV-DEC-135

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-135 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Security invariants cannot be weakened through any ordinary configuration override.** `local_only`, loopback binding, sensitive-content logging, and unsigned-plugin loading are permanent invariants. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | Never for these specific invariants. New invariants may be added; existing ones may not be removed without a formal architecture decision. |

---

### SOV-DEC-136

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-136 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Secrets use OS credential storage where available.** Windows Credential Manager, macOS Keychain, and Linux Secret Service are the target stores. An encrypted local fallback will be designed in a later phase. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | If a superior credential-management library emerges in later phases with project-owner approval. |

---

### SOV-DEC-137

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-137 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Runtime configuration loaders are deferred to later implementation phases.** Phase 3 (desktop), Phase 4 (backend). Step 10 defines contracts only. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | This decision is implementation-schedule-only. Loaders are confirmed as required for Phase 3 and Phase 4. |

---

### SOV-DEC-138

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-138 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 2 Step 10 does not configure dependencies or bootstrap tooling.** This step creates configuration contracts only. Dependency management is Phase 2 Step 11. Bootstrap tooling is Phase 2 Step 12. |
| **Source** | Phase 2 Step 10 |
| **Revisit condition** | This decision is historical — it records what Step 10 did. |

---

### SOV-DEC-139

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-139 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **pnpm is the approved future Node package manager.** All Sovereign Node workspace dependency management uses pnpm. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | If pnpm is abandoned or becomes unsupported; requires project-owner approval to change. |

---

### SOV-DEC-140

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-140 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **pnpm workspaces are the approved Node workspace strategy.** Each package owns its own manifest; root workspace declares membership. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | If workspace structure fundamentally changes in a future phase with project-owner approval. |

---

### SOV-DEC-141

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-141 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Corepack is the approved package-manager activation direction.** The exact pnpm version is declared in the root `package.json` `packageManager` field and activated by Corepack. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | If Corepack is removed from Node.js core; alternative mechanism requires approval. |

---

### SOV-DEC-142

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-142 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **uv is the approved future Python dependency-management tool.** All Sovereign Python backend dependency management uses uv. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | If uv becomes unsupported or incompatible; requires project-owner approval to change. |

---

### SOV-DEC-143

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-143 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **PEP 621 is the approved Python metadata standard.** The future Sovereign backend uses `pyproject.toml` with PEP 621-format project metadata. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | If a superseding PEP replaces PEP 621; migration requires documentation update. |

---

### SOV-DEC-144

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-144 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`pnpm-lock.yaml` is the approved Node lockfile.** It must be committed, generated only with the approved pnpm version, and never manually edited. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never — changing lockfile format requires a full workspace regeneration. |

---

### SOV-DEC-145

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-145 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`uv.lock` is the approved Python lockfile direction.** Exact placement confirmed during Step 12. It must be committed and generated only with the approved uv version. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Placement may be adjusted in Step 12 if uv workspace strategy requires it. |

---

### SOV-DEC-146

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-146 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Node development uses a supported LTS release line with one exact approved patch version.** Developers and CI must not use unrecorded system Node versions. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Updated when the approved patch version is changed through the toolchain update process. |

---

### SOV-DEC-147

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-147 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Python uses a supported CPython range with one exact preferred patch version for development and CI.** Minimum `>=3.10` (aligned with ForgeMind). |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Updated when the preferred patch version is changed through the toolchain update process. |

---

### SOV-DEC-148

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-148 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Package-manager versions (pnpm, uv) must be recorded exactly.** No developer-selected arbitrary version is permitted for lockfile generation. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Updated when tool versions are changed through the toolchain update process. |

---

### SOV-DEC-149

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-149 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Lockfiles are committed.** Lockfiles are part of the approved codebase. Generated only with approved tool versions. Never manually edited except in documented emergency recovery. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never — committed lockfiles are a permanent policy. |

---

### SOV-DEC-150

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-150 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Frozen installs are required for CI and release builds.** A build that resolves new versions outside the lockfile must fail, not silently accept them. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never — frozen install is a permanent reproducibility requirement. |

---

### SOV-DEC-151

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-151 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **ForgeMind dependency files remain unchanged until a dedicated migration step approves their conversion.** No automated bot or Sovereign workspace tooling may modify `requirements.txt` or `pyproject.toml`. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Only when a formal migration step is approved. |

---

### SOV-DEC-152

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-152 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Every direct dependency must have an identified owner and a stated purpose.** Ownerless or purposeless dependencies are not approved. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never — dependency ownership is a permanent governance requirement. |

---

### SOV-DEC-153

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-153 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Optional AI runtimes are not installed by default.** PyTorch, local inference engines, embedding libraries, and accelerator packages live in optional dependency groups. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never for the default-excluded principle. Optional groups may be expanded as features are implemented. |

---

### SOV-DEC-154

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-154 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Provider SDKs remain isolated and optional where practical.** Preferred approach: minimal HTTP abstraction. Provider SDK types must not leak into domain interfaces. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Individual provider SDK adoption requires a dependency change proposal. |

---

### SOV-DEC-155

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-155 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Git URL and direct-URL dependencies are prohibited by default.** A Git dependency requires written justification, immutable commit reference, provenance, license review, security review, and a removal plan. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Individual exceptions require a dependency change proposal with project-owner approval. |

---

### SOV-DEC-156

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-156 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **License and provenance reviews are mandatory before adopting any new dependency.** No dependency is accepted solely because its package metadata lists a permissive license. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Never — license and provenance review are permanent governance requirements. |

---

### SOV-DEC-157

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-157 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **High-risk dependency updates require a dedicated change proposal and project-owner approval.** High-risk packages include Electron, authentication, cryptography, secret storage, auto-update, code signing, and model deserialization libraries. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | Risk classification criteria may be refined. The requirement for dedicated review is permanent. |

---

### SOV-DEC-158

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-158 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 2 Step 11 defines the dependency strategy but does not configure package managers, install dependencies, or generate lockfiles.** All implementation actions belong to Phase 2 Step 12 or later. |
| **Source** | Phase 2 Step 11 |
| **Revisit condition** | This decision is historical — it records what Step 11 did. |

---

### SOV-DEC-159

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-159 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Node.js 26.6.0 is the Step 12 approved exact development Node version**, revised from the Step 11 baseline of 24.18.0. The revision was approved by the project owner (Option B — match installed tools). |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Updated when the next toolchain update is approved. |

---

### SOV-DEC-160

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-160 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **pnpm 11.20.0 is the exact workspace package-manager version**, revised from the Step 11 planned baseline of 11.10.0. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Updated when the next toolchain update is approved. |

---

### SOV-DEC-161

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-161 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Python 3.14.6 is the preferred exact Python version**. The Sovereign backend supports `>=3.14,<3.16`. Both revised from Step 11 baseline of 3.13.14/>=3.13,<3.15. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Updated when the next toolchain update is approved. |

---

### SOV-DEC-162

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-162 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **uv 0.12.1 generates the first Python lockfile**, revised from the Step 11 baseline of 0.11.28. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Updated when uv is upgraded through the toolchain update process. |

---

### SOV-DEC-163

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-163 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **pytest >=9.1,<10 is the only new Python dependency added in Step 12.** The resolved version is 9.1.1. It supports the foundation test suite. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Updated when pytest is upgraded. |

---

### SOV-DEC-164

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-164 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **The root Node package is private** (`private: true`). No Node runtime dependency is added at Step 12. The Sovereign backend project is non-package mode (`package = false`). |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Never for the private root requirement. |

---

### SOV-DEC-165

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-165 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Lockfiles are committed and generated by the exact approved tools.** `pnpm-lock.yaml` was generated by pnpm 11.20.0. `services/sovereign-backend/uv.lock` was generated by uv 0.12.1. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Lockfiles regenerated when manifests change or toolchain is updated. |

---

### SOV-DEC-166

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-166 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **The bootstrap utility uses only the Python standard library.** No third-party import is permitted in `scripts/bootstrap.py`. Bootstrap defaults to offline mode and read-only check behavior. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Never — stdlib-only is a permanent requirement for the bootstrap utility. |

---

### SOV-DEC-167

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-167 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Legacy and foundation tests are reported separately.** Group A (ForgeMind legacy), Group B (Sovereign foundation), Group C (combined). Totals must never be combined without per-group breakdown. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | Never — test group separation is a permanent reporting requirement. |

---

### SOV-DEC-168

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-168 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Phase 2 is complete after Step 12 approval.** Phase 3 begins with Step 13: Electron, React, and TypeScript Desktop Foundation. |
| **Source** | Phase 2 Step 12 |
| **Revisit condition** | This decision is historical. |

---

### SOV-DEC-169

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-169 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Electron 43.1.0 is the Step 13 desktop runtime.** |
| **Source** | Phase 3 Step 13 |

---

### SOV-DEC-170

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-170 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **React and React DOM 19.2.7 are the Step 13 renderer foundation.** |
| **Source** | Phase 3 Step 13 |

---

### SOV-DEC-171

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-171 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Vite 8.1.4 is the Step 13 build foundation.** Three separate Vite configs — main (ESM), preload (CJS), renderer (static). |
| **Source** | Phase 3 Step 13 |

---

### SOV-DEC-172

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-172 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **TypeScript remains on the 6.0 line (6.0.3) for Step 13.** TypeScript 7 adoption requires a separate compatibility evaluation. |
| **Source** | Phase 3 Step 13 |

---

### SOV-DEC-173

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-173 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Electron is a development dependency.** It must never be in the production dependencies array. |
| **Source** | Phase 3 Step 13 |
| **Revisit condition** | Never — packaging is a separate release concern. |

---

### SOV-DEC-174

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-174 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Renderer sandboxing, context isolation, and disabled Node integration are permanently required.** These settings may never be weakened. |
| **Source** | Phase 3 Step 13 |
| **Revisit condition** | Never. |

---

### SOV-DEC-175

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-175 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Only one typed IPC contract is allowed in Step 13:** `sovereign:desktop:get-app-runtime-info`. No generic execution, filesystem, shell, or backend channels. |
| **Source** | Phase 3 Step 13 |
| **Revisit condition** | New channels added in later steps via approved dependency on the shared contracts package. |

---

### SOV-DEC-176

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-176 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Native window framing remains enabled (`frame: true`).** Custom title bar is deferred to a future dedicated step. |
| **Source** | Phase 3 Step 13 |

---

### SOV-DEC-177

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-177 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Production renderer content is local (`file://`).** No remote content loading in production. Development server binds to loopback only. |
| **Source** | Phase 3 Step 13 |
| **Revisit condition** | Never for local production loading. |

---

### SOV-DEC-178

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-178 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Main navigation, design system, backend lifecycle, and packaging are all deferred to their respective later steps.** Step 13 creates only the foundation layer. |
| **Source** | Phase 3 Step 13 |
| **Revisit condition** | This is historical — records what Step 13 did. |

---

### SOV-DEC-179

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-179 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Step 14 uses an in-memory typed navigation registry.** No routing dependency is added. The registry is the single source of route metadata. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-180

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-180 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Home is the default route.** Nine initial navigation destinations are defined. Non-Home destinations remain honest placeholders identifying future phase and step ownership. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-181

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-181 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Navigation state is session-only.** Sidebar state and active route are held in React state only — no persistence, no localStorage, no cookies, no IndexedDB. |
| **Source** | Phase 3 Step 14 |
| **Revisit condition** | Persistence may be added in a later step with explicit approval. |

---

### SOV-DEC-182

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-182 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Local inline SVG icons are used.** No external icon dependency. Icons use `currentColor` for consistent dark-theme visibility. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-183

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-183 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Placeholder pages identify future phase and step ownership.** No fake feature data is permitted. No buttons that do nothing. No fake counts, data, or status. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-184

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-184 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Standard Tab navigation is the Step 14 keyboard baseline.** Skip link targets main content. Active route uses `aria-current="page"`. Collapsed items use `aria-label`. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-185

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-185 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Final design-system implementation remains deferred to Step 15.** Provisional local tokens extend the Step 13 baseline for layout dimensions and navigation colors only. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-186

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-186 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dashboard and settings functionality remain deferred to Step 17.** These are placeholder navigation destinations in Step 14. |
| **Source** | Phase 3 Step 14 |

---

### SOV-DEC-187

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-187 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **`@sovereign/design-system` is activated in Step 15 as a private workspace package.** It contains CSS and token metadata only. No React component exists in Step 15. |
| **Source** | Phase 3 Step 15 |

---

### SOV-DEC-188

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-188 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **CSS custom properties use the `--sov-` prefix.** Primitive and semantic token layers remain separate. Application CSS must not own authoritative color values. |
| **Source** | Phase 3 Step 15 |

---

### SOV-DEC-189

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-189 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dark is the only supported Step 15 theme.** Theme switching and theme persistence are deferred. System fonts are used — no external font is downloaded. |
| **Source** | Phase 3 Step 15 |

---

### SOV-DEC-190

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-190 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **WCAG 2.2 AA contrast is the applicable target. Contrast is tested without a new dependency.** White startup flash prevention is mandatory. Reduced-motion support is mandatory. |
| **Source** | Phase 3 Step 15 |

---

### SOV-DEC-191

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-191 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Reusable React components remain deferred to Step 16.** Dashboard and settings remain deferred to Step 17. Native title-bar styling remains untouched. |
| **Source** | Phase 3 Step 15 |
| **Revisit condition** | Historical — records what Step 15 did. |

---

### SOV-DEC-192

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-192 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Step 16 adds 21 approved reusable React components.** React is declared as a peer dependency only — not bundled. No new resolved external package was added. |
| **Source** | Phase 3 Step 16 |

---

### SOV-DEC-193

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-193 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Component classes use the `sov-` prefix. Variants use semantic names. Sizes use sm, md, lg. Native HTML controls (select, checkbox, input) are preferred.** |
| **Source** | Phase 3 Step 16 |

---

### SOV-DEC-194

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-194 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dialog uses the native `<dialog>` element. No portal library is required. Focus is restored on close. Tabs use roving focus and arrow keys. IconButton requires an accessible label.** |
| **Source** | Phase 3 Step 16 |

---

### SOV-DEC-195

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-195 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dashboard, onboarding, and settings remain deferred to Step 17. Advanced overlay components (tooltip, popover, dropdown, toast) remain deferred.** |
| **Source** | Phase 3 Step 16 |
| **Revisit condition** | Historical — records what Step 16 did. |

---

### SOV-DEC-196

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-196 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Home route ID remains `home`. The visible label becomes `Dashboard`.** This preserves route compatibility while presenting the correct product concept. |
| **Source** | Phase 3 Step 17 |

---

### SOV-DEC-197

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-197 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Settings becomes an available Step 17 route.** Dashboard and Settings are the two available routes; seven others remain placeholders. Route count remains nine. |
| **Source** | Phase 3 Step 17 |

---

### SOV-DEC-198

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-198 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Session preferences are memory-only.** Three preferences exist: interface density, motion preference, runtime-detail visibility. No browser storage is used. All reset on application restart. |
| **Source** | Phase 3 Step 17 |
| **Revisit condition** | Persistent settings are deferred to a later data/preference implementation phase. |

---

### SOV-DEC-199

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-199 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Onboarding is manually launched from the Dashboard.** It does not auto-open. State is memory-only. Completion is not persisted. Five steps: welcome, privacy, interface, navigation, finish. |
| **Source** | Phase 3 Step 17 |

---

### SOV-DEC-200

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-200 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Dashboard readiness data is static and truthful. No fake metrics, charts, or live-polling data exists.** The existing runtime IPC remains single-owner. No additional IPC channel was added. |
| **Source** | Phase 3 Step 17 |

---

### SOV-DEC-201

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-201 |
| **Date** | 2026-08-03 |
| **Status** | Confirmed |
| **Decision** | **Settings has no Save button and no persistent storage.** Privacy invariants are read-only controls. No API-key field, credential form, or provider configuration exists in Step 17. Step 18 owns accessibility and visual-baseline hardening. |
| **Source** | Phase 3 Step 17 |
| **Revisit condition** | Historical — records what Step 17 did. |

---

### SOV-DEC-202

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-202 |
| **Decision** | Step 18 adds no external audit package |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Electron provides all required capabilities for screenshot capture (capturePage), image decoding (nativeImage), and pixel comparison (getBitmap). Zero new external dependencies maintains lockfile stability and avoids supply-chain risk. |

---

### SOV-DEC-203

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-203 |
| **Decision** | Electron nativeImage provides PNG decoding and bitmap access for visual comparison |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | nativeImage.createFromPath decodes PNGs; getBitmap returns raw RGBA buffers for channel-by-channel comparison; createFromBitmap produces difference images. No pixelmatch, pngjs, or Sharp required. |

---

### SOV-DEC-204

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-204 |
| **Decision** | Visual baselines are platform-specific |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Font rendering, anti-aliasing, and system UI chrome differ between platforms. Copying baselines between platforms would hide real rendering differences and produce false passes or failures. |

---

### SOV-DEC-205

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-205 |
| **Decision** | Exactly five visual scenarios are approved |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | dashboard-expanded, dashboard-compact, settings-general, onboarding-preferences, models-placeholder cover the primary routes, density modes, and dialog states without creating an unmanageable combinatorial matrix. Additional scenarios require approval. |

---

### SOV-DEC-206

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-206 |
| **Decision** | Baseline updates require an explicit --update-baselines flag |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Silent baseline rewriting would allow visual regressions to pass unnoticed. Explicit approval prevents accidental acceptance of broken screenshots. |

---

### SOV-DEC-207

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-207 |
| **Decision** | Default visual operation is comparison-only |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | The visual runner must never silently create or replace baselines during normal test runs or production builds. Missing baselines are failures that require explicit update and approval. |

---

### SOV-DEC-208

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-208 |
| **Decision** | Visual failures create local difference artifacts |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | actual.png, expected.png, difference.png, and result.json in test-results/visual/<scenario-id>/ enable developers to inspect what changed. These files are gitignored. |

---

### SOV-DEC-209

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-209 |
| **Decision** | Audit reports remain local |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Accessibility, responsive, and visual reports are written to local test-results/ directories. No report upload or telemetry exists. Privacy is preserved. |

---

### SOV-DEC-210

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-210 |
| **Decision** | Route changes use polite live announcements |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | aria-live="polite" allows the current content to finish before announcing. The announcement uses the visible page heading label, not the internal route ID. Visual focus is not moved. |

---

### SOV-DEC-211

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-211 |
| **Decision** | Visual focus is kept separate from route announcements |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Moving visual focus on every route change would be disorienting. Announcements use a hidden live region. Only intentional actions (dialog open, step change) move focus. |

---

### SOV-DEC-212

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-212 |
| **Decision** | Accessibility target is WCAG 2.2 AA where applicable |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | WCAG 2.2 AA is the current standard for professional software. "Where applicable" acknowledges that a desktop Electron app may not be subject to all success criteria designed for web content. |

---

### SOV-DEC-213

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-213 |
| **Decision** | Step 18 is not a formal accessibility certification |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Automated checks and one-engineer manual review are insufficient for formal WCAG certification. Certification requires user testing with disabilities and qualified professional review. |

---

### SOV-DEC-214

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-214 |
| **Decision** | Keyboard-only verification is mandatory |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Keyboard-only usability is a core accessibility requirement. Physical keyboard navigation through the complete workflow must be verified for every desktop shell release. |

---

### SOV-DEC-215

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-215 |
| **Decision** | One available screen-reader smoke test is mandatory |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | At least one screen reader on the implementation platform must be tested. Cross-platform coverage is a future requirement; the current limitation must be documented. |

---

### SOV-DEC-216

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-216 |
| **Decision** | Forced-colors support is mandatory |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Windows High Contrast Mode and forced-colors media query affect a significant population of users with low vision. All meaningful UI indicators must remain visible without relying on color alone. |

---

### SOV-DEC-217

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-217 |
| **Decision** | Two-hundred-percent zoom usability is mandatory |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | WCAG SC 1.4.4 requires text to be resizable to 200% without loss of content or functionality. All essential controls must remain reachable at this zoom level. |

---

### SOV-DEC-218

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-218 |
| **Decision** | Four-hundred-percent zoom requires an honest assessment |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | WCAG SC 1.4.10 (Reflow) targets 320px effective width at 400% zoom. A desktop application with a 900px minimum viewport cannot fully comply. The limitation is documented honestly; no keyboard trap exists. |

---

### SOV-DEC-219

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-219 |
| **Decision** | No positive tabindex is permitted |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Positive tabindex values disrupt the natural DOM focus order and create unpredictable keyboard navigation. tabIndex={-1} is permitted only for programmatic focus management. |

---

### SOV-DEC-220

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-220 |
| **Decision** | Phase 3 completes only after all Step 18 gates pass |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | The desktop shell quality foundation must be complete before Phase 4 backend work begins. All accessibility, responsive, visual, security, regression, and preservation criteria must pass. |

---

### SOV-DEC-221

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-221 |
| **Decision** | Phase 4 backend work remains deferred to Step 19 |
| **Date** | 2026-08-04 |
| **Status** | Confirmed |
| **Rationale** | Step 18 is scope-bounded to accessibility, responsiveness, and visual baseline work. Python backend, database, models, agents, tools, and memory are Phase 4+ work. |

---

### SOV-DEC-222

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-222 |
| **Decision** | FastAPI is the Sovereign local backend API framework |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | FastAPI provides async-native ASGI, Pydantic integration, automatic OpenAPI (disabled by default), and a mature security model. It is well-maintained, has no Rust build requirement at the versions used, and is the established standard for Python API services. |

---

### SOV-DEC-223

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-223 |
| **Decision** | Uvicorn is the local ASGI server |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Uvicorn is the recommended production server for FastAPI. It is pure Python, has no Rust build requirement, and supports programmatic configuration required for pre-bound socket startup. |

---

### SOV-DEC-224

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-224 |
| **Decision** | Pydantic defines strict backend contracts |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Pydantic v2 provides validated configuration, frozen response models, SecretStr for token protection, and `model_dump()` for safe serialization. Version 2.13.4 has pre-built wheels for Python 3.14. |

---

### SOV-DEC-225

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-225 |
| **Decision** | HTTPX is permitted for backend API tests |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | HTTPX is the recommended async-capable HTTP client for FastAPI testing. Starlette's TestClient (included with FastAPI) provides synchronous ASGI testing, which is used instead of raw httpx.AsyncClient to avoid requiring pytest-asyncio. |

---

### SOV-DEC-226

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-226 |
| **Decision** | Backend source uses a src layout |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The src layout prevents accidental import of the package from the project root without installation, catches import errors earlier, and is the recommended practice for production Python packages. |

---

### SOV-DEC-227

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-227 |
| **Decision** | Backend binds only to 127.0.0.1 |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Using exactly 127.0.0.1 (not localhost, not ::1, not 0.0.0.0) is the most explicit loopback constraint. It avoids DNS resolution ambiguity, IPv6 fallback surprises, and network-interface selection nondeterminism. |

---

### SOV-DEC-228

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-228 |
| **Decision** | Default backend port is 0 (ephemeral) |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Ephemeral ports prevent conflicts with other local services, eliminate the need for port configuration in production, and are the standard approach for desktop-spawned local services. |

---

### SOV-DEC-229

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-229 |
| **Decision** | The OS selects the production local port |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | OS port assignment via socket.bind("127.0.0.1", 0) guarantees an available port without coordination. The actual port is discovered through the startup descriptor. |

---

### SOV-DEC-230

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-230 |
| **Decision** | The server pre-binds its socket |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Pre-binding reads the actual assigned port before Uvicorn starts, allowing the startup descriptor to report the correct port before the server is fully accepting connections. |

---

### SOV-DEC-231

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-231 |
| **Decision** | Startup discovery uses a versioned stdout descriptor |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | A machine-readable prefix + JSON line on stdout separates discovery from logging (stderr). The version field allows consumers to validate compatibility before parsing. |

---

### SOV-DEC-232

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-232 |
| **Decision** | Backend logs use stderr; startup descriptor uses stdout |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Separating channels allows Electron main to read stdout for the descriptor and pipe stderr to a log file without mixing concerns. |

---

### SOV-DEC-233

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-233 |
| **Decision** | Authentication uses bearer tokens |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Bearer tokens over HTTP on loopback are sufficient for a local-only service. JWT is unnecessary complexity for a single-consumer local service with no user accounts. |

---

### SOV-DEC-234

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-234 |
| **Decision** | Electron main will own token generation in Step 20 |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Electron main uses crypto.randomBytes for cryptographically secure tokens, stores the token in main-process memory, passes it to the backend child process via env, and uses it to authenticate IPC-proxied requests. |

---

### SOV-DEC-235

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-235 |
| **Decision** | Renderer never receives the backend token |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The renderer sandbox could be compromised by malicious content. The token in the renderer would expose the entire backend API to potential injection attacks. All backend access is mediated by the typed IPC bridge. |

---

### SOV-DEC-236

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-236 |
| **Decision** | Token is supplied through process environment |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The child process environment is controlled by Electron main. The OS does not expose child environment to other processes on modern systems. This is the standard method for secret delivery to subprocesses. |

---

### SOV-DEC-237

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-237 |
| **Decision** | Token is never accepted through CLI arguments |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | CLI arguments are visible in process listings (`ps`, Task Manager). Accepting the token through --auth-token would expose it to other users on the same machine. |

---

### SOV-DEC-238

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-238 |
| **Decision** | Token comparison uses constant-time comparison |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | String equality in Python short-circuits on first mismatch, enabling timing-based token enumeration. secrets.compare_digest runs in constant time regardless of where the mismatch occurs. |

---

### SOV-DEC-239

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-239 |
| **Decision** | Liveness is the only unauthenticated endpoint |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Liveness returns only {"status": "alive"} — no sensitive information. A process monitor may need to check liveness without a token. All operational endpoints require authentication. |

---

### SOV-DEC-240

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-240 |
| **Decision** | CORS is disabled by default |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The renderer must never call the backend directly. No browser-to-backend flow is intended. Enabling CORS would allow any compromised web content in the renderer to call backend APIs. |

---

### SOV-DEC-241

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-241 |
| **Decision** | Proxy headers are not trusted |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | X-Forwarded-Host and similar headers can be spoofed. For a local-only service, no reverse proxy is expected. Trusting proxy headers would allow Host header bypass attacks. |

---

### SOV-DEC-242

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-242 |
| **Decision** | API documentation is disabled by default |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The Swagger UI and ReDoc expose the full API schema. They are useful for development but should not be active in production to reduce the API surface area. |

---

### SOV-DEC-243

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-243 |
| **Decision** | Structured errors use stable public codes |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Stable codes allow consumers to programmatically distinguish error types without parsing human-readable messages. Python exception class names are not exposed as codes. |

---

### SOV-DEC-244

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-244 |
| **Decision** | Structured logs exclude bodies and secrets |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Request and response bodies may contain user data or credentials. Logs are written to a potentially persistent stderr stream. Exclusion prevents accidental data leakage. |

---

### SOV-DEC-245

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-245 |
| **Decision** | Uvicorn default access logging is disabled |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Uvicorn's default access log may include raw paths or query strings containing sensitive identifiers. The request-context middleware emits safe structured events with controlled fields. |

---

### SOV-DEC-246

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-246 |
| **Decision** | No database is added in Step 19 |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Database schema design, migration strategy, and ORM choice require separate planning. Step 19 establishes the service foundation only. SQLite and persistence are Phase 4 Step 21+ work. |

---

### SOV-DEC-247

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-247 |
| **Decision** | No desktop integration is added in Step 19 |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | The backend must be independently runnable and testable before desktop integration. Decoupling the foundation from the integration reduces risk and allows isolated verification of both layers. |

---

### SOV-DEC-248

| Field | Value |
|---|---|
| **Decision ID** | SOV-DEC-248 |
| **Decision** | Step 20 owns backend lifecycle and authenticated desktop connection |
| **Date** | 2026-08-05 |
| **Status** | Confirmed |
| **Rationale** | Electron process management (spawn, monitor, restart, shutdown) and IPC bridge authentication are a distinct architectural concern that requires the backend foundation to be stable first. |
