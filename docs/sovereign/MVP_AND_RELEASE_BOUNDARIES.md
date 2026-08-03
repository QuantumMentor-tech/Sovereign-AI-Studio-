# Sovereign AI Studio MVP and Release Boundaries

> **Document type:** Release boundary and milestone definitions
> **Status:** Confirmed for Phase 1 Step 4

---

## 1. Purpose

This document defines the precise boundaries between each release stage. It specifies what
is required, what can slip with approval, what is restricted, and what is deferred. It also
defines the entry and exit criteria for each stage, and the rules that block release.

---

## 2. Release-Level Definitions

| Level | Label | Target Step | Status |
|---|---|---|---|
| A | Existing Legacy Foundation | — | Existing (ForgeMind Step 27) |
| B | Internal Alpha | Phase 10, Step 63 | Planned |
| C | Practical MVP | Phase 11, Step 70 | Planned |
| D | Advanced Platform | Phase 15, Step 93 | Planned |
| E | Production Beta | Phase 17, Step 105 | Planned |
| F | Version 1.0 | Phase 18, Step 110 | Planned |

---

## 3. Existing Legacy Baseline (Level A)

**Definition:** The audited ForgeMind Studio codebase frozen at tag `forgemind-legacy-v0.1.0`,
commit `d7bfc4b072f1a2d5315bb0cffbf49e12514cb5e8`.

**Required capabilities already present:**
- Full NanoText-Core scratch-model pipeline
- All four JSON configuration schemas
- Python CLI with 30+ commands
- pytest test suite (103/123 passing)
- Diagnostic tooling and repair suggestions
- Release preparation tooling

**Entry criteria:** Already satisfied — baseline is frozen and tagged.
**Exit criteria:** Formally migrated into Sovereign Model Lab (planned for Phase 15, Step 93).
**Compatibility:** All formats and CLI behaviors protected by `FORGEMIND_COMPATIBILITY_CONTRACT.md`.

---

## 4. Internal Alpha Boundary (Level B — Step 63)

**Definition:** The platform foundation is operational for internal developer testing.
Not ready for external users. Polished specialist agents not required.

### Entry Criteria (prerequisites before alpha begins)

- Phase 1 Steps 1–9 completed and approved (vision, scope, architecture, migration, foundation)
- Repository structure established
- Development environment documented
- Build and test automation baseline established

### Alpha Required Capabilities (P0 — blocks alpha declaration)

**Desktop and Backend**
- Desktop application builds and launches on all three supported platforms
- Local Python backend starts, serves requests, and shuts down cleanly
- Desktop-to-backend communication works (streaming, cancellation, health monitoring)
- Error states are visible and informative
- Loading and empty states are implemented
- Basic keyboard navigation is functional

**Core Data Layer**
- SQLite database initializes cleanly on first launch
- Schema migrations are versioned and tested
- Projects and workspaces can be created, opened, and deleted
- Model registry supports add, update, and remove operations
- Artifact records are stored and retrievable

**Model Runtime**
- At least one compatible local model format is loadable
- Streaming generation is functional
- Generation can be cancelled
- Context limits are enforced
- Hardware detection reports CPU/GPU/memory availability

**Security Foundations**
- External provider API keys are stored encrypted
- Local-only mode disables all external network calls
- Tool permissions are enforced at the execution layer
- Audit events are written for all tool uses

**Memory Foundations**
- Conversation memory is retained within a session
- User can explicitly save content to long-term memory
- Memory deletion removes data completely
- Local documents can be ingested for retrieval

**Sovereign Core Foundation**
- Intent classification produces a structured result
- Task routing dispatches to the correct agent registry entry
- At least one working specialist agent (Sovereign Assistant minimum)
- Approval gate triggers before configured high-risk actions
- Task history is persisted and queryable

### Alpha Features Allowed to Slip (P1)

- Polished onboarding flow (P1 — plain functional UI acceptable)
- All six MVP specialist agents (P1 — one required, others may be partial)
- Full visual-regression test suite (P1 — critical paths only required)
- Complete provider configuration UI (P1 — CLI configuration acceptable)
- Complete memory management UI (P1 — basic view and delete required)

### Alpha Exclusions (Deferred — not blocking alpha)

- Polished and evaluated specialist agents
- Media, audio, and video agents
- Restricted high-risk agents
- Model fine-tuning or distillation UI
- Model Lab desktop integration
- Production-quality installers
- Complete onboarding
- Public distribution

### Alpha Exit Criteria

- All alpha P0 requirements pass verification
- No critical data-loss or security defects remain
- All three platforms launch successfully
- Local-only mode verified to produce no external requests
- Cancellation does not corrupt project state
- At least one end-to-end workflow completes successfully in automated test

---

## 5. MVP Boundary (Level C — Step 70)

**Definition:** The platform is usable by target users for meaningful professional work.
All six specialist agents are operational. Users can accomplish real tasks with guidance.

### Entry Criteria

- Internal alpha exit criteria are satisfied
- All six specialist agent implementations are feature-complete
- Agent evaluation benchmarks are established (even if thresholds are provisional)
- User-acceptance testing has been planned

### MVP Required Capabilities (P0 — blocks MVP declaration)

**All internal alpha P0 capabilities, plus:**

**Sovereign Assistant (P0)**
- Intent classification and agent routing functional
- Summarization workflows complete
- Task planning and decomposition work
- Permission-aware responses implemented

**Sovereign Coder (P0)**
- Repository inspection with permission
- Code explanation with source reference
- Change proposal with preview (no silent file edits)
- Approval-gated file editing in workspace
- Test execution with output report
- Git workflow (status, diff, commit) with user approval
- Change report produced for every tool-based task
- File-change rollback supported

**Sovereign Writer (P0)**
- Article and blog post drafting
- Edit and rewrite workflows
- Email copy drafting with tone controls
- Product description and script writing
- All outputs produced without mandatory external providers

**Sovereign Business (P0)**
- Professional email drafting with approval gate before sending
- Proposal and report generation
- SOP drafting and meeting summarization
- Business template library

**Sovereign Research (P0)**
- Local document analysis with retrieval
- Multi-source comparison
- Citation organization
- Knowledge collection management
- Explicit disclosure of unsupported claims

**Sovereign Market (P0)**
- SEO content briefs from keyword input
- Keyword organization by intent
- SEO metadata drafting
- Outreach personalization
- Marketing plan drafting
- Approval required before any external publishing

**Platform Controls (P0)**
- Local-only mode verified on all platforms
- External escalation always requires user approval
- Selected agent and model visible during every task
- Generation stoppable at any time
- Tool execution cancellable
- Tool permissions viewable per agent
- Complete task history viewable
- Memory manageable (view, edit, delete)
- File-change recovery available for all coding tasks
- Platform functional without cloud account

### MVP Features Allowed to Slip (P1)

- Full visual-regression coverage beyond critical paths (P1)
- Extended keyboard shortcut library (P1)
- Complete platform documentation (P1 — core user guide required)
- Secondary agent enhancements beyond MVP specification (P1)
- Performance optimization beyond minimum functional thresholds (P1)

### MVP Exclusions (Deferred)

- Video, audio, and image agents
- Restricted high-risk assistants (finance, legal, healthcare, cybersecurity)
- Teacher-student improvement pipeline
- Full Model Lab desktop integration
- Plugin system or marketplace
- Mobile applications
- Browser-only version
- Autonomous social publishing
- Autonomous email sending without approval
- Datacenter features

### MVP Exit Criteria

- All MVP P0 requirements pass verification
- All six specialist agents pass their provisional benchmark minimum
- No critical data-loss, privacy, or security defects remain
- Local-only mode passes all privacy gate tests
- Approval gates verified on all platforms
- Rollback verified for all file-change workflows
- Emergency stop verified
- Agent disabling verified
- Memory deletion verified
- No unapproved external requests in privacy test suite

---

## 6. Advanced Platform Boundary (Level D — Step 93)

**Definition:** Later specialist agents, governed model improvement, and full Model Lab
desktop integration are operational. Platform supports the full scope of planned capabilities.

### Entry Criteria

- MVP exit criteria satisfied
- Advanced agent specifications approved
- Model improvement governance framework designed and reviewed
- ForgeMind migration path verified (Phase 1 Step 6 complete)

### Advanced Platform Required Capabilities (P0 for this stage)

- UI/UX and design coordination agent (planned)
- Image-workflow coordination agent (planned)
- Audio and voice agent (planned)
- Video-workflow agent (planned)
- Social-media management agent (restricted — approval required for publishing)
- Education and tutoring assistant (planned)
- Restricted finance assistant (restricted — qualified human review required)
- Restricted legal assistant (restricted — lawyer review required)
- Restricted healthcare assistant (restricted — clinician review required)
- Defensive cybersecurity assistant (restricted — authorization required)
- Teacher-student comparison workflow (planned)
- Human dataset review and approval workflow (planned)
- LoRA and QLoRA preparation workflow (planned)
- Distillation workflow (planned)
- Model evaluation pipeline (planned)
- Model promotion and rollback (planned)
- Full ForgeMind Model Lab desktop integration (planned)

### Advanced Exclusions (Still deferred at this stage)

- Proprietary frontier LLM development
- Datacenter infrastructure
- Enterprise multi-tenant collaboration
- Mobile applications
- Public plugin marketplace

---

## 7. Production Beta Boundary (Level E — Step 105)

**Definition:** The platform has passed comprehensive security, privacy, quality, and
cross-platform validation. It is ready for external testing with willing beta participants.

### Entry Criteria

- Advanced platform exit criteria satisfied
- Complete threat model documented
- Security testing plan approved

### Beta Required Capabilities (P0 — blocks beta declaration)

- All prompt-injection protections implemented and passing tests
- All data-exfiltration protections implemented and passing tests
- Encrypted secrets verified at rest and in transit (where applicable)
- Permission enforcement hardened and audited
- Audit logs complete, accurate, and exportable
- Emergency stop functional on all platforms
- Privacy controls verified and documented
- WCAG 2.2 AA accessibility audit complete
- All unit, integration, and end-to-end tests passing
- Visual-regression baselines established and verified
- Agent benchmarks documented and meeting provisional targets
- Performance benchmarks run on all supported hardware tiers
- Windows, macOS, and Linux hardening verified

### Beta Blocking Rules

A beta release must be blocked by any of the following:

- Unresolved critical data-loss defect
- Unresolved critical security finding
- Unapproved external data transfer in any test configuration
- Broken permission enforcement
- Broken cancellation that corrupts project state
- Broken rollback for any supported destructive action
- Failing critical automated tests
- Unresolved critical accessibility blocker
- Critical crash on any supported platform
- Corrupt data migration (schema or artifact)
- Missing privacy disclosure in user-visible product
- Any autonomous behavior in restricted high-risk domain
- Inability to disable all external providers
- Inability to delete all stored memory

---

## 8. Version 1.0 Boundary (Level F — Step 110)

**Definition:** The platform is ready for public release with documentation, onboarding,
installable packages, and disclosure of known limitations.

### Entry Criteria

- Production beta exit criteria satisfied
- Release candidate produced
- Final security review complete
- Final privacy review complete

### Version 1.0 Required Capabilities (P0 — blocks v1.0 declaration)

- Installable builds for Windows, macOS, and Linux available
- Offline model and dependency installation guidance complete
- Onboarding flow tested with target users
- Complete user documentation for all primary workflows
- Upgrade path from earlier builds documented
- Uninstall guidance complete and tested
- Backup and recovery guidance complete
- Known limitations published and accurate
- No undisclosed critical issues

### Version 1.0 Exclusions (Still not committed at v1.0)

- Enterprise multi-tenant administration
- Mobile applications
- Browser-only or web-companion version
- Public plugin marketplace
- Proprietary frontier LLM
- Datacenter infrastructure
- Autonomous high-risk professional decisions

---

## 9. Features Allowed to Slip

Features that may be deferred to the next release stage with project-owner written approval:

| Feature | Stage Where Slip Is Acceptable | Condition |
|---|---|---|
| Polished onboarding flow | Alpha | Plain functional UI acceptable |
| Non-critical specialist agent enhancements | MVP | Core MVP specification must be met |
| Extended keyboard shortcuts | MVP | Core keyboard navigation required |
| Full visual-regression suite | Alpha, MVP | Critical paths required |
| Secondary provider configurations | Alpha | One approved provider sufficient |
| Complete documentation | MVP | Core user guide required |
| Performance optimization beyond minimum functional | MVP | Must not block core workflows |

---

## 10. Features That Block Release

At every release stage, the following are hard blockers:

| Blocker | Blocking Stage(s) |
|---|---|
| Data-loss risk (unresolved critical) | All stages |
| Secret or credential exposure | All stages |
| Unapproved external data transfer | All stages |
| Broken permission enforcement | Alpha and later |
| Broken cancellation with state corruption | Alpha and later |
| Broken rollback for supported destructive actions | MVP and later |
| Critical automated test failures | MVP and later |
| Critical accessibility blockers | Beta and later |
| Critical crash on any supported platform | Alpha and later |
| Corrupt data migration | Alpha and later |
| Missing required privacy disclosure | MVP and later |
| Autonomous behavior in restricted high-risk domain | All stages |
| Inability to disable external providers | Alpha and later |
| Inability to delete stored memory | Alpha and later |
| Missing installer or uninstall function | v1.0 |
| Missing backup and recovery guidance | v1.0 |

---

## 11. Restricted Features

The following features are planned but restricted — they require additional safety,
privacy, or domain-specific review before deployment at any release stage:

| Feature | Restriction Reason | Minimum Requirements Before Deployment |
|---|---|---|
| Restricted finance assistant | Financial harm risk | Qualified human review requirement; explicit human-oversight disclaimer; no autonomous execution |
| Restricted legal assistant | Legal harm risk | Lawyer review requirement; explicit disclaimer; no autonomous legal judgment |
| Restricted healthcare assistant | Medical harm risk | Clinician review requirement; no diagnosis or prescription; explicit disclaimer |
| Defensive cybersecurity assistant | Misuse risk | Authorization requirement; no offensive actions; audit logging |
| Social-media management agent | Reputational harm risk | Approval required before every publish action |
| HR and recruitment advisory | Discrimination risk | Human decision-maker required for all personnel actions |

---

## 12. Deferred Features

The following are explicitly deferred beyond version 1.0 or to a separate product decision:

- Mobile applications
- Browser-only or web-companion version
- Enterprise multi-tenant administration
- Team collaboration and shared workspaces
- Cloud synchronization of projects or memory
- Public open plugin marketplace
- Large-scale distributed training infrastructure
- Datacenter scheduling or management
- Proprietary frontier LLM development
- Autonomous social publishing without per-post approval
- Autonomous customer communication without approval
- Hardware-cluster management

Deferred does not mean approved. Each deferred capability requires a separate scope decision.

---

## 13. Release-Stage Entry Criteria Summary

| Stage | Entry Requirements |
|---|---|
| Alpha | Steps 1–9 complete; architecture and foundation phases approved |
| MVP | Alpha exit criteria met; all six agents feature-complete; benchmarks established |
| Advanced | MVP exit criteria met; advanced specs approved; migration path verified |
| Beta | Advanced exit criteria met; threat model complete; security testing planned |
| v1.0 | Beta exit criteria met; release candidate produced; final reviews complete |

---

## 14. Scope-Freeze Procedure

When a release stage is approaching, the scope for that stage is frozen:

1. Project owner declares scope freeze for the target stage
2. No new P0 requirements are added without formal change process
3. All P1 and P2 items are reviewed and confirmed or deferred
4. A scope-freeze summary is documented in the decision ledger
5. Any subsequent additions require the full scope-change process (see `PRODUCT_SCOPE.md`)

---

## 15. Emergency De-Scope Procedure

If a blocking issue requires removing a feature to avoid delaying release:

1. Engineer or product owner identifies the feature that must be de-scoped
2. Impact assessment is written (which users are affected, which workflows break)
3. The project owner must approve the de-scope in writing
4. A decision ledger entry is created
5. The feature is moved to the next release stage
6. Documentation and user-facing descriptions are updated to reflect the change
7. Known limitations are updated

Emergency de-scoping is not a mechanism for reducing quality standards.
