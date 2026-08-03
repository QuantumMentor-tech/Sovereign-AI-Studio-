# Sovereign AI Studio Product Scope

> **Document type:** Authoritative product scope definition
> **Status:** Confirmed for Phase 1 Step 4
> **Architecture status:** Not yet defined (Phase 1 Step 5)
> **Implementation status:** Not started

---

## 1. Purpose

This document defines the official scope of Sovereign AI Studio — what the platform will
build, for whom, at which release stage, and with what boundaries. It is the authoritative
reference for prioritization decisions, release planning, and scope-change governance.

All capability claims in this document describe planned future work unless explicitly
marked as existing in ForgeMind Studio.

---

## 2. Product Definition

Sovereign AI Studio is a planned local-first, human-controlled AI work platform for the
desktop. It will coordinate local small language models, specialist agents, optional external
LLM teachers, controlled tools, user-approved memory, and local knowledge retrieval inside
a professional cross-platform desktop application.

The platform preserves ForgeMind Studio and NanoText-Core as the Sovereign Model Lab
foundation for scratch-model research and development.

**Primary product form:** Cross-platform desktop application (Windows, macOS, Linux)
**Advanced interface:** Local Python CLI (existing ForgeMind Studio CLI preserved)
**Current status:** Legacy preserved, vision defined, scope being defined — implementation not started

---

## 3. Problem Statement

### Core Problems

**P-001: Cloud dependency for capable AI work**
Most capable AI tools require sending user data to external servers. Users who need privacy,
offline capability, or cost control have limited alternatives.

**P-002: One-model-for-everything overconfidence**
Presenting a single model as universally expert produces unreliable results. No small local
model is simultaneously expert in software engineering, legal analysis, medical documentation,
creative writing, and financial planning.

**P-003: Weak visibility into agent actions**
Many AI systems execute actions — file writes, web searches, code changes — without clearly
informing users what is happening, providing a review opportunity, or offering cancellation.

**P-004: Fragmented tooling**
Developers and knowledge workers use separate tools for writing, coding, research, project
management, and communication. No unified local workspace coordinates AI assistance across
these workflows with consistent permissions and governance.

**P-005: Uncontrolled data and memory**
AI systems that automatically retain conversation history or use user content as training
data without consent create privacy and trust risks.

**P-006: Inaccessible scratch-model development**
The full pipeline for preparing data, training a local model, evaluating it, and safely
improving it remains complex and inaccessible without specialized tooling.

**P-007: No unified local-first AI environment**
No mature, open, local-first desktop platform currently combines practical AI assistance,
specialist agents, model development, and human-controlled governance.

---

## 4. Target Users

See `USER_PERSONAS_AND_JOBS.md` for detailed personas. Summary:

| Persona | Primary Need |
|---|---|
| Local AI Developer | Model experimentation, tool integration, logs, Model Lab |
| Freelancer and Digital Professional | Writing, research, SEO, email, local privacy |
| Software Developer and Technical Builder | Code assistance, Git, terminal, test support |
| Student and AI Learner | Learning support, local model experiments, affordability |
| Researcher and Knowledge Worker | Document search, summarization, citation, privacy |
| Small Business Operator | Email, proposals, reports, marketing, templates |
| Privacy-Conscious Power User | Local-only mode, visible network behavior, memory control |

---

## 5. Primary User Value

- Perform useful AI-assisted work locally without mandatory cloud accounts
- Choose the appropriate model or specialist agent for each task
- Retain full control over what tools execute, what data transfers, and what is remembered
- Build and improve local language models through governed, reversible workflows
- Work across coding, writing, research, and business domains with focused specialists

---

## 6. Existing ForgeMind Foundation (Scope Level A)

The following capabilities exist today in ForgeMind Studio and are confirmed by the Phase 1
Step 1 audit. They are preserved exactly as audited. They are not planned — they already work.

| Capability | Module | Status |
|---|---|---|
| Text dataset preparation and cleaning | `src/data_prep.py` | Existing — verified |
| Custom BPE tokenizer training | `src/tokenizer_train.py`, `src/tokenizer_io.py` | Existing — verified |
| Binary token shard generation | `src/shard_writer.py` | Existing — verified |
| NumPy memmap dataset loading | `src/dataset.py` | Existing — verified |
| Transformer model configuration | `src/model.py` — `LocalForgeConfig` | Existing — verified |
| Causal self-attention | `src/model.py` — `CausalSelfAttention` | Existing — verified |
| Full model forward pass and loss | `src/model.py` — `LocalForgeSLM` | Existing — verified |
| Training loop with gradient accumulation, AMP | `src/train.py` | Existing — implemented |
| Validation loop with overfitting detection | `src/train.py` | Existing — implemented |
| Checkpoint save/load/resume | `src/checkpoint.py` | Existing — verified |
| Local inference with sampling controls and streaming | `src/inference.py` | Existing — implemented |
| Diagnostics and health checks | `src/diagnostics.py` | Existing — partial (health check broken) |
| CLI safety validation | `src/cli_safety.py` | Existing — verified |
| Release preparation | `src/release_prep.py` | Existing — verified |
| pytest test suite (123 tests) | `tests/` | Existing — 103/123 pass |

These capabilities form Scope Level A and the Sovereign Model Lab foundation.

---

## 7. Scope Levels

### Level A — Existing Legacy Foundation
Capabilities confirmed in the ForgeMind Studio audit. Preserved exactly.
Must remain functional throughout all Sovereign migration phases.

### Level B — Internal Alpha (Phase 10, Step 63)
Platform foundation capabilities. Desktop application launches. Local backend runs.
Core subsystems operational. Not yet ready for external users. No polished specialist agents required.

### Level C — Practical MVP (Phase 11, Step 70)
All six specialist agents operational. Users can accomplish real professional tasks.
Local-only mode works. Permission controls work. Memory management works.
The platform is usable by target users with guidance.

### Level D — Advanced Platform (Phases 12–15, Step 93)
Later specialist agents. Governed model improvement. Full Model Lab desktop integration.
Teacher-student pipeline. Advanced evaluation. Dataset and adapter tooling.

### Level E — Production Beta (Phases 16–17, Step 105)
Security hardening. Comprehensive testing. Threat modeling. Cross-platform validation.
Accessibility audit. Performance benchmarking.

### Level F — Version 1.0 (Phase 18, Step 110)
Installable builds. Onboarding. Documentation. Final security and privacy review.
Release candidates. Known-limitations disclosure. Upgrade and uninstall guidance.

---

## 8. Internal Alpha Scope (Level B — Step 63)

**Desktop Foundation (P0)**
- Desktop application launches on Windows, macOS, and Linux
- Main navigation renders and responds
- Dark design system is implemented
- Settings page is available
- Error, loading, and empty states are displayed consistently
- Basic keyboard navigation functions
- Basic accessibility support (focus states, labels, contrast)

**Local Backend (P0)**
- Local Python service starts and stops safely
- Desktop-to-backend communication is functional
- Structured error responses work
- Streaming events reach the frontend
- Task cancellation works
- Health monitoring endpoint works

**Local Data (P0)**
- SQLite storage operational
- Projects and workspaces can be created
- Model registry exists
- Dataset and artifact records exist
- Schema migrations are versioned

**Local Model Runtime (P0)**
- Supported local model formats can be discovered
- Models can be loaded and unloaded
- Streaming generation is functional
- Cancellation stops generation
- Context management is implemented
- Model profiles are supported
- Hardware detection reports available resources

**External LLM Gateway (P0)**
- Provider abstraction layer exists
- Approved providers can be configured
- API keys are stored securely (encrypted)
- Provider selection works
- Usage controls are enforced
- Error handling is implemented
- Local-only mode disables all external requests

**Sovereign Core Foundation (P0)**
- Intent classification runs
- Task routing dispatches to agents
- Planning foundation exists
- Agent registry is operational
- Model selection follows configured policy
- Approval gates trigger on configured risk thresholds
- Retry and recovery work for recoverable failures
- Task history is recorded

**Tool Runtime Foundation (P0)**
- Tool registry exists
- File-read tool foundation works
- File-write tool foundation works with approval gate
- Terminal sandbox foundation exists (restricted scope)
- Git-read tool foundation works
- Research/web tool foundation exists
- Tool permissions are enforced per agent
- Audit events are written for tool use

**Memory and Knowledge Foundation (P0)**
- Conversation memory is retained within a session
- User can explicitly save items to long-term memory
- Project memory is scoped per workspace
- Local document ingestion pipeline works
- Retrieval (RAG) from ingested documents works
- Memory export is available
- Memory deletion is complete and immediate
- Stored memory is encrypted at rest where required

**Alpha Exclusions**
- All six polished specialist agents are not required
- Media, audio, video agents out of scope
- High-risk restricted assistants out of scope
- Model fine-tuning UI not required
- Complete Model Lab desktop integration not required
- Production installers not required
- Polished onboarding not required
- Public distribution not required

---

## 9. Practical MVP Scope (Level C — Step 70)

The MVP includes everything from the internal alpha plus the following.

**Sovereign Assistant (P0)**
- General chat with intent classification
- Task planning and decomposition
- Agent and model routing awareness
- Summarization
- Permission-aware responses
- Escalation to appropriate specialists

**Sovereign Coder (P0)**
- Read approved repository files with permission
- Explain code clearly
- Propose code changes with preview
- Edit approved files in controlled workspace
- Run approved tests with output report
- Use Git in controlled, sandboxed workflows
- Produce completion reports for all tool-based tasks
- Support rollback of file changes

**Sovereign Writer (P0)**
- Draft articles, blog posts, and long-form content
- Edit and rewrite submitted content
- Draft email copy and subject lines
- Write product descriptions and scripts
- Apply tone controls (formal, conversational, persuasive)
- Operate without requiring external providers

**Sovereign Business (P0)**
- Draft professional emails with approval gate for sending
- Produce business proposals and reports
- Draft standard operating procedures
- Summarize meetings and produce action items
- Fill business document templates
- Draft customer-support responses with approval gate

**Sovereign Research (P0)**
- Analyze locally ingested documents with retrieval
- Summarize approved sources
- Compare multiple sources
- Organize citations and references
- Support knowledge collection workflows
- Clearly disclose when information is uncertain or uncited

**Sovereign Market (P0)**
- Produce SEO content briefs from keyword inputs
- Organize and group keywords by intent
- Write SEO-optimized metadata and page titles
- Draft outreach personalization snippets
- Produce marketing plans and campaign-content drafts
- Require approval before external publishing

**MVP Platform Requirements (P0)**
- Local-only mode produces no external requests
- External escalation requires explicit user approval
- Selected agent and model are visible to the user
- Generation can be stopped at any time
- Tool execution can be cancelled
- Tool permissions are reviewable per agent
- Task history is viewable
- Memory can be reviewed, edited, and deleted
- Failed agent file changes can be recovered
- Platform operates without a mandatory cloud account

**MVP Exclusions**
- Video and audio editing agents
- Medical diagnosis or prescription
- Autonomous legal advice
- Autonomous financial execution
- Offensive cybersecurity
- Enterprise multi-user administration
- Public plugin marketplace
- Mobile applications or browser-only version
- Proprietary frontier LLM
- Datacenter infrastructure
- Unsupervised self-training
- Fully autonomous social publishing
- Fully autonomous email sending without approval

---

## 10. Advanced Platform Scope (Level D — Step 93)

Planned for Phases 12–15. Not required for MVP.

- UI/UX and product design agent (planned)
- Image-workflow coordination agent (planned)
- Audio and voice workflow agent (planned)
- Video-workflow coordination agent (planned)
- Social-media management agent (restricted, planned)
- Education and tutoring assistant (planned)
- Restricted finance assistant (restricted, planned)
- Restricted legal assistant (restricted, planned)
- Restricted healthcare administrative assistant (restricted, planned)
- Defensive cybersecurity assistant (restricted, planned)
- Synthetic dataset generation workflow (planned)
- Teacher-model response comparison (planned)
- Human dataset review and approval workflow (planned)
- LoRA and QLoRA preparation tooling (planned)
- Distillation workflow (planned)
- Model evaluation pipeline (planned)
- Model promotion and rollback workflow (planned)
- ForgeMind Model Lab desktop integration (planned)
- Dataset and tokenizer management interface (planned)
- Training-job management interface (planned)
- Checkpoint registry desktop interface (planned)
- Diagnostics desktop interface (planned)

---

## 11. Production Beta Scope (Level E — Step 105)

Planned for Phases 16–17.

- Complete threat model documented and reviewed
- Prompt-injection protections implemented and tested
- Data-exfiltration protections implemented and tested
- Encrypted secret management verified
- Permission enforcement hardened and tested
- Audit logs complete and exportable
- Emergency stop verified on all platforms
- Privacy controls verified on all platforms
- Unit test coverage targets met
- Integration test suite complete
- End-to-end test suite complete
- Visual-regression test baselines established
- Accessibility audit complete (WCAG 2.2 AA target)
- Agent benchmark results documented
- Performance benchmarks run on reference hardware tiers
- Stress and resource tests complete
- Windows-specific hardening verified
- macOS-specific hardening verified
- Linux-specific hardening verified

Beta must not be declared while unresolved critical security or data-loss risks exist.

---

## 12. Version 1.0 Scope (Level F — Step 110)

Planned for Phase 18.

- Approved desktop package strategy confirmed
- Installable builds for Windows, macOS, and Linux
- Offline model and dependency installation guidance
- Onboarding flow complete
- User documentation complete for all major workflows
- Sample workspaces included
- Release candidate produced and reviewed
- Final security review passed
- Final privacy review passed
- Final regression review passed
- Upgrade guidance documented
- Uninstall guidance documented
- Backup and recovery guidance documented
- Known limitations published
- Feedback and roadmap communication prepared

Version 1.0 does not guarantee coverage of every profession or provider.

---

## 13. Capability Priorities

See `REQUIREMENTS_TRACEABILITY.md` for individual requirement priorities.

**P0 — Mandatory for the target release stage:**
Core platform launch, local-only mode, model loading, six MVP specialist agents,
permission enforcement, approval gates, cancellation, memory management,
Model Lab compatibility, emergency stop, basic accessibility, installer integrity.

**P1 — Important, deferrable with owner acceptance:**
Advanced UI polish, secondary agent enhancements, non-critical performance targets,
extended provider support, secondary onboarding flows.

**P2 — Optional enhancement:**
Additional themes, extended keyboard shortcuts, secondary language support,
non-critical analytics, convenience integrations.

**Deferred:** Advanced agents, fine-tuning UI, marketplace, mobile, enterprise collaboration,
proprietary LLM, datacenter features.

**Research:** Specific quantization formats, distillation techniques, plugin protocol,
exact performance thresholds.

**Restricted:** High-risk domain agents (finance, legal, healthcare, cybersecurity) —
require additional oversight and domain-specific review before deployment.

---

## 14. Primary Workflows

See `MVP_AND_RELEASE_BOUNDARIES.md` for release-stage assignments. Summary:

| Workflow | Description | Release Stage |
|---|---|---|
| WF-01 Local Conversation | User interacts with a local model directly | Alpha |
| WF-02 Routed Assistance | Sovereign Core selects agent and model | Alpha |
| WF-03 Optional External Escalation | Difficult task sent to external model with approval | Alpha |
| WF-04 Local Document Research | RAG over ingested local documents | Alpha |
| WF-05 Coding Task | Coder inspects repo, proposes, edits, tests, reports | MVP |
| WF-06 Writing and Business Task | Specialist drafts content or business document | MVP |
| WF-07 Tool Execution | Agent requests and uses permitted tool | Alpha |
| WF-08 Memory Management | User reviews, edits, exports, or deletes memory | Alpha |
| WF-09 Model Management | User discovers, configures, and loads local models | Alpha |
| WF-10 Provider Management | User configures and controls optional providers | Alpha |
| WF-11 Model Lab | ForgeMind pipeline accessed through desktop interface | Advanced (Step 93) |
| WF-12 Teacher-Student Improvement | Governed learning loop with human approval | Advanced (Step 93) |

---

## 15. Local-First Boundary

**Local-first means:**
- Local models and agents are the default
- External services are explicitly opt-in and visible
- Local-only mode disables all external requests and is tested independently
- No feature requires a cloud account to function
- Offline capability is tested on every supported platform

**Local-first does not mean:**
- External LLMs are forbidden
- Every response must come from a local model
- Online features are unsupported
- Local model quality must match frontier model quality

---

## 16. External-Provider Boundary

- External providers are optional and configurable
- Provider use requires explicit user configuration
- Each external request is visible to the user before or at execution
- Sensitive data requires additional confirmation before external transfer
- Providers can be fully disabled (local-only mode)
- No specific provider is hardcoded as a dependency
- Provider credentials are encrypted at rest
- Usage limits are user-controlled

---

## 17. Agent-Autonomy Boundary

- Agents assist and recommend — they do not act autonomously on consequential tasks
- File modifications require explicit approval before execution
- Code deployment requires review
- External transfers require approval
- Email and social content requires approval before sending or publishing
- Terminal commands run in sandboxed scope
- Git commits require user approval
- Agents cannot expand their own tool permissions

---

## 18. Model-Improvement Boundary

- Conversation data is not training data by default
- Explicit opt-in and human approval are required at every pipeline stage
- Training datasets are versioned, reviewable, and deletable
- External LLM responses are not trusted as ground truth without human review
- Model improvements must be evaluated before promotion
- Rollback must be available after every promotion
- Unsupervised self-training is not permitted

---

## 19. High-Risk Domain Boundary

High-risk domains are restricted to advisory or copilot mode only.

**Restricted (require additional oversight):**
- Finance and accounting: no autonomous investment execution, fund transfers, or tax filing
- Legal documentation: no final legal judgments, no acting as autonomous lawyer
- Healthcare: no diagnosis, prescription, or dosage decisions without clinician review
- Cybersecurity: defensive analysis only, no offensive operations
- HR and hiring: no autonomous hiring or termination decisions
- Government services: no autonomous eligibility determinations

These features are planned for Phase 12 or later, restricted in scope, and require
domain-specific safety review before deployment.

---

## 20. Cross-Platform Boundary

- Windows, macOS, and Linux are the three supported platforms
- Each platform requires independent build verification
- Platform-specific limitations must be documented at release
- Path handling must be portable (no hardcoded platform-specific separators)
- Installer and uninstall flows are tested per platform
- Local-only mode is verified on each platform

---

## 21. Data and Privacy Boundary

- User data does not leave the machine without explicit user knowledge
- Memory is opt-in for persistence beyond a session
- Memory deletion is immediate and complete
- Training data collection requires per-data-type opt-in
- Secrets and credentials are encrypted at rest
- Audit logs are for the user's benefit, not external reporting
- No silent telemetry

---

## 22. Compatibility Boundary

The following ForgeMind formats must be preserved or explicitly migrated with approval:

| Format | Preservation Requirement |
|---|---|
| Checkpoint schema (`checkpoint_version=1`) | Preserve or migrate with versioned schema |
| Tokenizer format (HuggingFace BPE JSON) | Preserve exactly |
| Shard format (raw binary, `meta.json` schema) | Preserve exactly |
| Config schemas (all four JSON files) | Preserve exactly |
| CLI command names | Preserve exactly — new commands may be added |
| Model forward signature | Preserve exactly |

Any change to these formats requires a formal migration plan (Phase 1 Step 6 scope).

---

## 23. Deferred Scope

The following are explicitly deferred to phases beyond the MVP:

- Mobile applications (not in initial 18-phase roadmap)
- Browser-only or web-companion version
- Enterprise multi-tenant administration
- Team collaboration and shared workspaces
- Cloud synchronization of projects or memory
- Public plugin marketplace
- Large-scale distributed training infrastructure
- Datacenter scheduling
- Proprietary frontier LLM development
- Autonomous publishing or customer communication without approval
- Autonomous high-risk professional decisions
- Hardware-cluster management

Deferred does not mean approved. Deferred capabilities require a separate scope decision.

---

## 24. Scope Change Process

A change to any confirmed P0 requirement, release stage, or non-goal requires:

1. Written proposal describing the change and reason
2. Impact assessment covering affected requirements, users, and release stages
3. Phase ownership assignment for the new or modified requirement
4. Security review if the change affects permissions, data handling, or external transfer
5. Privacy review if the change affects data retention, memory, or external transmission
6. Compatibility review if the change affects ForgeMind formats or CLI behavior
7. Test impact assessment
8. Roadmap impact assessment
9. Project-owner written approval
10. Decision ledger entry (new SOV-DEC-xxx)
11. Vision manifest update
12. Traceability document update

---

## 25. Approval Status

| Field | Value |
|---|---|
| Vision approved | Yes (Phase 1 Step 3) |
| Product scope defined | Yes (Phase 1 Step 4) |
| Architecture defined | No (Phase 1 Step 5) |
| Migration plan defined | No (Phase 1 Step 6) |
| Implementation started | No |
| Current step | Phase 1 Step 4 |
| Next step | Phase 1 Step 5 — Master System Architecture Blueprint |
| Project-owner approval required | Yes, before Phase 1 Step 5 begins |
