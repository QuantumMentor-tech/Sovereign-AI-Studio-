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
