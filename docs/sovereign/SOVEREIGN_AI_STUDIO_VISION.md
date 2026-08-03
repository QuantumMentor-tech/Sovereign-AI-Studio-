# Sovereign AI Studio Vision

> **Document type:** Authoritative product vision
> **Status:** Approved for Phase 1 Step 3
> **Sovereign application implementation status:** Not started

---

## 1. Executive Vision

Sovereign AI Studio is a planned local-first, human-controlled AI work platform. It will
coordinate local small language models, specialist agents, optional external LLM teachers,
controlled tools, user-approved memory, and local knowledge retrieval inside a professional
cross-platform desktop application.

The platform will preserve the ForgeMind Studio model-development toolkit as its Sovereign
Model Lab — keeping the full NanoText-Core scratch-Transformer research workflow available
for developers, researchers, and model experimenters.

Sovereign AI Studio is not yet implemented. What exists today is the ForgeMind Studio
foundation — a complete offline Python and PyTorch SLM toolkit — preserved and ready to
become the Model Lab of the future platform.

---

## 2. Why the Project Is Evolving

ForgeMind Studio is a functional and well-built offline SLM developer toolkit. It covers
data preparation, custom tokenizer training, shard generation, a scratch Transformer
architecture, training, validation, checkpoints, local inference, diagnostics, and release
preparation. It is the right foundation for the work ahead.

However, ForgeMind Studio was designed as a developer tool for building and experimenting
with small language models. It is not:

- A general-purpose AI work platform for diverse daily tasks
- A system that coordinates multiple specialist agents
- A platform that manages optional external LLM assistance with controlled policies
- A memory system with user consent controls
- A tool runtime with permission enforcement
- A desktop application accessible to non-developer users
- A governed model-improvement pipeline with approval workflows

The vision for Sovereign AI Studio addresses these gaps — not by discarding ForgeMind, but
by building a larger, professional platform around it. ForgeMind Studio is the technical
foundation, not a failed project to be replaced.

---

## 3. Mission

Sovereign AI Studio's mission is to give individuals and small teams a locally-owned,
privacy-respecting AI work environment that:

- Handles private, routine, and specialized tasks locally without mandatory cloud dependence
- Provides useful specialist assistance across coding, writing, research, business, and
  other practical professional domains
- Allows controlled, policy-governed use of external LLM assistance when needed
- Keeps the user in authority over which models run, what tools execute, what data transfers
  externally, and what information is stored or forgotten
- Preserves a full scratch-model research and development workflow for local SLM experimentation
- Operates honestly — stating clearly what it can and cannot do, and showing its work

---

## 4. Problem Statement

The current landscape of AI tools presents several practical problems that Sovereign AI Studio
intends to address:

**Cloud dependence and data exposure.** Most capable AI tools require sending data to external
servers. Users cannot easily control what data leaves their machine, when, or under what terms.

**One-model-for-everything limitations.** Presenting a single model as expert in coding,
medicine, law, marketing, creative writing, finance, and every other domain simultaneously
produces overconfident and unreliable results. No single small model is an expert in every
profession.

**Weak visibility into agent actions.** Many AI assistants execute actions — file writes,
web searches, code runs — without clearly informing the user what is happening or offering
an opportunity to review or cancel.

**Fragmented tools.** Developers and knowledge workers use separate tools for writing,
coding, research, task management, and communication. There is no unified local workspace
that coordinates AI assistance across these workflows.

**Uncontrolled data and memory.** AI systems that automatically remember past conversations
or use them as training data without explicit user consent create privacy risks.

**Difficulty building and improving local SLMs.** The full pipeline for preparing data,
training a local model, evaluating it, and safely deploying improvements remains complex and
inaccessible without specialized tooling.

**Lack of a unified local AI work environment.** There is no mature, open, local-first desktop
platform that combines practical AI assistance, specialist agents, model development, and
human-controlled governance in a single coherent product.

---

## 5. Vision Statement

Sovereign AI Studio will be the local AI work platform where individuals and teams accomplish
meaningful work with specialist AI agents, remain in control of their data and decisions, build
and improve local language models, and choose when and whether external AI assistance is used —
all from a professional desktop environment that respects privacy, operates offline by default,
and never acts without the user's knowledge.

---

## 6. Intended Product Experience

The following describes the intended future experience at a high level. This experience is
planned, not yet implemented.

1. **The user submits a task** — in a desktop chat workspace, a project workspace, or via CLI.
2. **Sovereign Core classifies the intent** — determining the task type, required capability,
   risk level, and applicable policies.
3. **Policies and permissions are checked** — confirming that the selected tool, model, or
   agent is approved for this type of task.
4. **A suitable model, agent, or tool is selected** — a local SLM, a specialist agent, an
   external LLM teacher, a local tool, or a combination.
5. **Risky actions require approval** — before executing file writes, external transfers, code
   runs, or other consequential operations, the user receives a preview and approves or cancels.
6. **Work is executed** — transparently, with progress visible to the user.
7. **Results are validated** — output quality is assessed against available evaluation criteria.
8. **The user receives a clear report** — showing which agent, model, tool, and policy handled
   the work.
9. **Approved outcomes may later support model improvement** — under governed, versioned, and
   reversible workflows with explicit human approval at each stage.

---

## 7. Local-First Strategy

**Local-first means the platform defaults to local operation.** It does not mean every task
must always remain local, or that external services are forbidden.

In practice, local-first means:

- Local models and agents are the default for capable tasks
- External services are opt-in, not opt-out
- The user can always see when external services are being used
- A local-only mode will exist in the future platform for users who require it
- Data does not leave the machine without the user's knowledge and approval
- Offline capability is a first-class concern, not an afterthought
- Local models will improve over time to handle more tasks locally

Local-first does not mean:
- External LLMs are forbidden
- Every response must come from a local model
- Cloud-hosted services can never be used
- Local-only mode is the only available mode

The user controls this boundary.

---

## 8. Multi-Model Strategy

Sovereign AI Studio is designed to work with multiple model types, not to depend on a single
model for everything. The planned model landscape includes:

**Local SLMs (NanoText-Core and similar scratch models)**
Custom small Transformer models trained from scratch using the ForgeMind pipeline. Suitable
for controlled experiments, domain-specific research, and environments where the full training
provenance must be known.

**Practical local open-weight models**
Compatible quantized or fine-tuned models from the broader open-weight model ecosystem.
Suitable for capable, fast, locally-private daily tasks including coding, writing, and analysis.

**Specialist model adapters**
Future fine-tuned adapters, LoRA layers, or domain-specific checkpoints applied on top of
base models to improve performance for specific professional domains.

**External LLM teachers and fallbacks**
Optional external providers used under explicit user permission. External LLMs may serve as
teachers (providing reference answers for evaluation and training), reviewers (checking local
model output quality), planners (decomposing complex tasks), or difficult-task fallbacks.

**Provider neutrality**
The platform will not require any specific external provider. External provider use is
optional, configurable, and visible to the user.

---

## 9. Teacher-Student Strategy

The planned model-improvement workflow is a governed learning loop. This loop is planned —
it is not yet implemented.

```
Task
  → Local model produces a response
    → Optional: External teacher produces a reference response
      → Comparison and evaluation (automated scoring + human review)
        → Human approves the training example
          → Example enters a versioned training dataset
            → Fine-tuning or distillation on approved data
              → Evaluation against held-out criteria
                → Human approves promotion to production
                  → Updated model deployed
                    ↕
                  Rollback available if quality regresses
```

Governing principles for this loop:

- Conversation data is not automatically training data. Explicit approval is required.
- External LLM answers are not automatically trusted as ground truth.
- Training datasets are versioned and human-reviewed before use.
- Model improvements must be evaluated before deployment.
- Promotion and rollback are both available at every stage.
- The user can inspect and delete training examples.

---

## 10. Specialist-Agent Strategy

One local model cannot reliably serve as a simultaneous expert in software engineering,
medical documentation, legal analysis, financial planning, creative writing, SEO strategy,
and every other professional domain. Presenting it as such produces overconfident, unreliable,
and potentially harmful results.

Sovereign AI Studio instead plans to use combinations of:

- **Specialist system instructions** that constrain an agent to its defined domain
- **Tool permissions** that limit which tools each agent can access
- **Knowledge collections** relevant to the agent's domain
- **Retrieval-augmented generation** to ground responses in verified documents
- **Domain-specific adapters or fine-tuned models** where feasible
- **Separate checkpoints** for domains requiring isolated model state
- **External model fallbacks** for tasks exceeding local model capability
- **Evaluation suites** to measure and verify specialist quality over time

The exact implementation method for each specialist will be decided in later steps.
What is confirmed here is the strategy: focused specialists with bounded scope, not a
single unbounded general agent.

---

## 11. Model Lab Strategy

**The Sovereign Model Lab is the planned integration of ForgeMind Studio capabilities into
the Sovereign AI Studio desktop platform.**

The Model Lab will preserve the full NanoText-Core research workflow:

- Text dataset preparation and cleaning
- Custom BPE tokenizer training and serialization
- Binary token shard generation
- Transformer decoder architecture from scratch
- Training with gradient accumulation, cosine LR schedule, and checkpoints
- Validation with overfitting detection
- Local inference with sampling controls and streaming
- Diagnostics and health checks
- Release preparation

The Model Lab will be accessible from the Sovereign AI Studio desktop interface and from the
developer CLI. It will remain a first-class capability — not a hidden legacy subsystem.

ForgeMind Studio source code and NanoText-Core architecture are preserved exactly as audited
in Phase 1 Step 1. They will not be renamed or restructured until a formal, tested migration
plan is approved and executed.

---

## 12. Human-Control Strategy

The user is the final authority in Sovereign AI Studio. The platform is designed to assist,
not to act autonomously without knowledge or consent.

**Planned control mechanisms include:**

- **Approval gates** — risky or consequential actions pause for user review before executing
- **Tool permissions** — each agent has a defined, limited set of tools it is allowed to use
- **Read-only mode** — agents can be restricted to read-only operations
- **Change previews** — proposed file edits, code changes, or messages shown before execution
- **Cancellation** — in-progress operations can be interrupted
- **Emergency stop** — a hard halt mechanism for all active agent activity
- **Audit history** — a record of which agent, model, tool, and policy handled each action
- **Rollback** — the ability to undo approved changes to files, model state, or memory
- **Memory deletion** — users can delete specific memories or clear all stored context
- **Agent disabling** — individual agents can be turned off without affecting others
- **Model-version rollback** — previously promoted model versions can be restored
- **Cloud disable controls** — external providers can be fully disabled

None of these control mechanisms exist yet. They are planned features.

---

## 13. Privacy Strategy

**Local data stays local by default.**

The platform will not send user data, file contents, prompts, or conversation history to
external services without the user's explicit knowledge and approval.

**Memory requires consent.**

The platform will not automatically store conversation history as persistent memory without
the user enabling this explicitly. Long-term memory, project memory, and knowledge collections
will be user-controlled, inspectable, and deletable.

**External provider awareness.**

When an external provider is used, the user will be informed before data is sent. The user
will be able to see which provider received which data and under what policy.

**No silent telemetry.**

Sovereign AI Studio will not silently collect usage data, model outputs, prompts, or
behavioral signals. Any optional feedback or telemetry will require explicit opt-in.

**Training data governance.**

Conversation data, user documents, and agent outputs are not automatically used as model
training data. Explicit approval is required at each stage of the training data pipeline.

---

## 14. Safety Strategy

**Tool constraints.**

Agents will not receive unrestricted access to the operating system, file system, network,
email, Git repositories, web browsers, or external accounts. Tool access is governed by
explicit permissions assigned per agent and per task.

**High-risk professional domains.**

Certain professional domains carry inherent risks when AI systems act without qualified human
oversight. The following domains are planned as restricted advisors or controlled copilots —
not autonomous actors:

- Medical and clinical: no diagnosis, prescriptions, or dosage decisions without clinician review
- Legal: no final legal judgments, no acting as an autonomous lawyer
- Financial: no autonomous investment execution or fund transfers
- Tax: no autonomous filing
- Cybersecurity: defensive analysis only; offensive operations are not supported
- Hiring and HR: no autonomous hiring or termination decisions
- Government and public services: no autonomous eligibility determinations

Human review is mandatory for high-risk domain outputs.

**Prompt-injection awareness.**

The platform's design must account for the risk of prompt injection — where malicious content
in processed documents or retrieved data attempts to override agent instructions. Defense
mechanisms will be specified in later architecture and security phases.

**Honest failure.**

When an agent cannot complete a task reliably, it must say so. Producing confident but
incorrect output in high-stakes domains is worse than reporting uncertainty.

---

## 15. Platform Form

**Primary product: Desktop application.**

Sovereign AI Studio's main user-facing product will be a cross-platform desktop application.
The target platforms are Windows, macOS, and Linux. The desktop framework and specific
technology choices will be confirmed in Phase 1 Step 5 (Master System Architecture Blueprint).

**Local Python AI backend.**

The desktop application will communicate with a local Python AI backend that manages model
execution, agent orchestration, tool use, memory, and the ForgeMind Model Lab. The transport
mechanism between the desktop frontend and Python backend will be defined in Step 5.

**Developer CLI.**

The existing ForgeMind Studio Python CLI will remain available for developers, advanced users,
model lab operations, automation, testing, diagnostics, and recovery. The CLI is not being
removed. New Sovereign-specific CLI commands may be added in later phases.

**Local storage.**

User data, memory, knowledge collections, model checkpoints, training datasets, and audit
records will be stored locally. The specific storage format, encryption approach, and backup
strategy will be defined in Step 5.

**Optional external providers.**

External LLM providers may be configured by the user. They are never required. When configured,
their use is policy-governed and visible.

**No browser-only mode.**

Sovereign AI Studio is not intended to become a browser-only web application. A local desktop
application is the primary form. Web-based access, if ever considered, would be a separate
decision requiring separate approval.

---

## 16. Intended Users

At a high level, Sovereign AI Studio is intended for:

- **Developers** — writing code, reviewing changes, automating workflows, running model experiments
- **Freelancers** — managing client deliverables, writing proposals, handling business communication
- **Content writers** — drafting, editing, researching, and publishing written content
- **SEO and digital-marketing professionals** — keyword research, content briefs, campaign planning
- **Researchers** — reading papers, summarizing sources, building knowledge collections
- **Students** — learning support, writing assistance, research organization
- **Small teams** — shared project context, delegated specialist tasks, coordinated workflows
- **Local-AI learners** — experimenting with local model training and inference
- **Privacy-conscious users** — needing AI assistance without mandatory cloud data transfer
- **Model experimenters** — building, training, evaluating, and improving local SLMs

Detailed target personas, user journeys, and acceptance criteria belong to Phase 1 Step 4.

---

## 17. Long-Term Direction

Sovereign AI Studio is expected to develop gradually across its 18-phase, 110-step roadmap.
The intended progression:

1. **Legacy preservation and vision** (Phase 1) — auditing and freezing ForgeMind, establishing
   the Sovereign vision, defining scope and architecture
2. **Core platform foundation** — basic desktop application shell, local Python backend,
   communication layer, and project structure
3. **Local model integration** — connecting practical local open-weight models to the platform
4. **Initial specialist agents** — implementing the six MVP specialist agents with bounded tools
5. **Memory and knowledge** — user-controlled memory, project context, local document retrieval
6. **Teacher-student pipeline** — governed training data collection, fine-tuning, and evaluation
7. **Model Lab integration** — connecting ForgeMind Studio capabilities to the desktop interface
8. **Security hardening** — prompt-injection defenses, permission auditing, threat modeling
9. **Cross-platform release preparation** — verified behavior across Windows, macOS, and Linux
10. **Advanced agents and capability expansion** — additional specialists, tool integrations,
    and profession-specific support

Future phases may include proprietary model research if warranted by prior work. No commitment
to building a frontier-scale LLM is made here.

---

## 18. What Success Looks Like Strategically

Success for Sovereign AI Studio is measured qualitatively at this stage. Quantitative metrics
will be defined in Phase 1 Step 4.

**Useful local work.** Users can complete meaningful coding, writing, research, and business
tasks using local models without mandatory cloud dependence.

**Controlled model routing.** The system selects the appropriate model or agent for each task
according to explicit policies, and the user can inspect and override those decisions.

**Reliable specialist agents.** Each specialist agent performs reliably within its defined
domain scope and declines tasks outside that scope honestly.

**User trust.** Users understand what the system is doing, can verify its work, and can
stop or undo actions they did not intend.

**Preserved privacy.** No user data reaches external services without explicit knowledge and
approval. Local-only mode works without network access.

**Clear auditability.** The platform maintains a record of which agent, model, tool, and
policy handled each significant action.

**Safe model improvement.** The governed learning loop produces verifiable, approved, and
reversible model improvements without silently using user data.

**Stable Model Lab integration.** ForgeMind Studio capabilities remain functional and
accessible throughout the Sovereign platform's development.

---

## 19. Current Reality

**What currently exists:**

- ForgeMind Studio — a complete offline Python and PyTorch SLM developer toolkit
- NanoText-Core — the scratch Transformer research engine with training, inference, and diagnostics
- Phase 1 Step 1 audit — a complete forensic record of the ForgeMind codebase
- Phase 1 Step 2 legacy baseline — a frozen Git commit and annotated tag (`forgemind-legacy-v0.1.0`)
- Phase 1 Step 3 vision documents — this file and the accompanying governance documentation

**What does not yet exist:**

- Sovereign AI Studio desktop application
- Local Python AI backend
- Sovereign Core orchestrator
- Specialist agents (Sovereign Assistant, Coder, Writer, Business, Research, Market)
- Memory and knowledge system
- Tool runtime with permission enforcement
- External LLM provider integration
- Teacher-student training pipeline
- Model Lab desktop integration
- Any Sovereign AI Studio UI components

---

## 20. Vision Approval Status

| Field | Value |
|---|---|
| **Approved project name** | Sovereign AI Studio |
| **Approved strategic direction** | Local-first desktop AI platform with specialist agents and preserved Model Lab |
| **Current phase** | Phase 1 |
| **Current step** | Step 3 — Vision Rebaseline |
| **Next step** | Step 4 — Product Scope and Success Criteria |
| **Project-owner approval** | Required before Phase 1 Step 4 begins |

This vision document reflects the confirmed strategic decisions as of Phase 1 Step 3.
The project owner must review and approve the vision before detailed scope and architecture
work proceeds in Steps 4 and 5.

---

## 21. Product Scope and Success Criteria

Phase 1 Step 4 has defined the detailed product scope, user personas, release boundaries,
and success measurement framework. The following documents provide the specifics:

| Document | Contents |
|---|---|
| [`PRODUCT_SCOPE.md`](PRODUCT_SCOPE.md) | Full product definition, capability levels, workflows, and scope boundaries |
| [`MVP_AND_RELEASE_BOUNDARIES.md`](MVP_AND_RELEASE_BOUNDARIES.md) | Alpha (Step 63), MVP (Step 70), Advanced (Step 93), Beta (Step 105), v1.0 (Step 110) boundaries |
| [`SUCCESS_CRITERIA_AND_KPIS.md`](SUCCESS_CRITERIA_AND_KPIS.md) | Functional, reliability, privacy, security, agent quality, and UI/UX gates |
| [`NON_GOALS_AND_EXCLUSIONS.md`](NON_GOALS_AND_EXCLUSIONS.md) | Explicit exclusions and deferred capabilities |
| [`REQUIREMENTS_TRACEABILITY.md`](REQUIREMENTS_TRACEABILITY.md) | 126 P0 requirements with owner phases, steps, and verification methods |

The architecture has not yet been defined. Phase 1 Step 5 (Master System Architecture Blueprint)
will define the technical architecture, service boundaries, and deployment topology.
