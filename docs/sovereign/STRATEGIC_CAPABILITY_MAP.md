# Sovereign AI Studio Strategic Capability Map

> **Document type:** Strategic capability overview
> **Status:** Confirmed for Phase 1 Step 3
> **Note:** This document is strategic planning — not a detailed requirements specification.
> Detailed scope, acceptance criteria, and performance targets belong to Phase 1 Step 4.

All Sovereign AI Studio capabilities listed here are **planned** unless explicitly marked
as existing in ForgeMind or preserved legacy. Use only the vocabulary defined at the end of
this document to classify capability status.

---

## Layer 1: User Experience

The future Sovereign AI Studio desktop application is planned to provide the following
workspaces and management areas. All are planned — none currently exist.

| Area | Description | Status |
|---|---|---|
| Dashboard | Overview of active agents, recent activity, system health, and quick actions | Planned for Sovereign |
| Chat workspace | Conversational interface for interacting with the Sovereign Assistant and other agents | Planned for Sovereign |
| Agent workspace | Structured task workspace for complex multi-step agent workflows | Planned for Sovereign |
| Project workspace | Persistent context area for ongoing projects with memory and knowledge collections | Planned for Sovereign |
| Model management | Interface for discovering, loading, managing, and evaluating local models | Planned for Sovereign |
| Tool management | Interface for reviewing, enabling, and configuring tool permissions per agent | Planned for Sovereign |
| Knowledge | Interface for managing knowledge collections, document ingestion, and retrieval | Planned for Sovereign |
| Memory | Interface for reviewing, editing, and deleting conversation and long-term memory | Planned for Sovereign |
| Model Lab | Desktop integration of ForgeMind Studio capabilities for scratch-model development | Planned for Sovereign |
| Activity | Audit history viewer showing agent actions, model decisions, and tool uses | Planned for Sovereign |
| Security | Permission review, secret management, data transfer controls, and policy configuration | Planned for Sovereign |
| Settings | Platform configuration, provider setup, appearance, and accessibility settings | Planned for Sovereign |

---

## Layer 2: Sovereign Core

Sovereign Core is the planned central orchestration and policy-control layer.
It does not yet exist. The following are its planned responsibilities.

| Component | Description | Status |
|---|---|---|
| Intent classification | Determining the type, domain, and requirements of an incoming task | Planned for Sovereign |
| Task planning | Decomposing complex tasks into steps and sequencing agent or tool actions | Planned for Sovereign |
| Agent and model routing | Selecting the appropriate specialist, local model, or external fallback | Planned for Sovereign |
| Confidence evaluation | Assessing whether a local model can handle a task reliably | Planned for Sovereign |
| Permission enforcement | Checking tool permissions and policy rules before any action executes | Planned for Sovereign |
| Approval routing | Presenting consequential actions to the user for review and approval | Planned for Sovereign |
| Retry and recovery | Handling task failures with appropriate retry logic and error reporting | Planned for Sovereign |
| Rollback coordination | Orchestrating the reversal of completed actions when requested | Planned for Sovereign |
| Audit history | Recording all significant agent actions, decisions, and policy applications | Planned for Sovereign |
| Emergency stop | Immediately halting all active agent and tool activity | Planned for Sovereign |

---

## Layer 3: Model Systems

The platform plans to support multiple model categories. Specific model selections and
runtime implementations will be defined in Phase 1 Step 5.

| Component | Description | Status |
|---|---|---|
| NanoText-Core scratch SLMs | Transformer models trained from scratch via ForgeMind pipeline | Existing in ForgeMind |
| Practical local open-weight models | Compatible quantized or fine-tuned models from the open-weight ecosystem | Planned for Sovereign |
| Quantized local models | Models reduced in precision (e.g., 4-bit, 8-bit) for efficient local inference | Planned for Sovereign |
| Specialist adapters (LoRA/QLoRA) | Domain-specific adapters applied on top of base models | Planned for Sovereign |
| External LLM providers | Optional API-accessible models (teacher, reviewer, fallback) | Planned for Sovereign |
| Provider abstraction layer | A gateway that mediates between Sovereign Core and external providers | Planned for Sovereign |
| Model profiles | Configurations describing local model location, format, and capabilities | Planned for Sovereign |
| Model evaluation | Automated and human-in-the-loop evaluation of model quality | Planned for Sovereign |

---

## Layer 4: Specialist Agents

The six confirmed initial MVP specialists are listed below. All are planned — none currently exist.

| Specialist | Domain | Risk Level | Human Approval Required | Status |
|---|---|---|---|---|
| Sovereign Assistant | General assistance, productivity, scheduling, task coordination | Low to medium | For consequential actions | Planned for Sovereign |
| Sovereign Coder | Code generation, review, debugging, refactoring, documentation | Medium to high | Required for code changes | Planned for Sovereign |
| Sovereign Writer | Drafting, editing, proofreading, content structure, publishing prep | Low to medium | User review for publication | Planned for Sovereign |
| Sovereign Business | Email drafting, proposals, business documents, meeting notes, workflow | Medium | Approval required for sending | Planned for Sovereign |
| Sovereign Research | Summarizing sources, literature review, fact extraction, citation | Medium | Source verification by user | Planned for Sovereign |
| Sovereign Market | SEO strategy, keyword research, content briefs, campaign planning | Medium | Campaign execution approval | Planned for Sovereign |

---

## Layer 5: Tool System

The tool system is planned. Specific tool implementations will be defined in Phase 1 Step 5
and subsequent phases. The following high-level tool categories are anticipated.

| Tool category | Examples | Status |
|---|---|---|
| File tools | Read, write, search, and organize local files within permitted scope | Planned for Sovereign |
| Terminal | Execute shell commands within approved, sandboxed scope | Planned for Sovereign |
| Git | Read repository state, diff, commit within permitted project scope | Planned for Sovereign |
| Browser and research | Perform web searches, retrieve pages, extract information | Planned for Sovereign |
| Documents | Read, create, and edit structured documents (text, markdown, PDF) | Planned for Sovereign |
| Spreadsheets | Read and generate tabular data | Planned for Sovereign |
| Email | Draft emails; sending requires explicit approval gate | Planned for Sovereign |
| Databases | Query local databases within permitted schema and read scope | Planned for Sovereign |
| Design and media | Coordinate design workflows; image generation integration TBD | Future research |
| Productivity connectors | Integrations with calendars, task managers, and note-taking tools | Planned for Sovereign |

All tool access is subject to the least-privilege principle. No agent receives unrestricted
tool access.

---

## Layer 6: Memory and Knowledge

The memory and knowledge system is planned. All components require explicit user action to
enable. Automatic memory retention without user consent is forbidden.

| Component | Description | Status |
|---|---|---|
| Conversation memory | Short-term context retained within a session | Planned for Sovereign |
| User-approved long-term memory | Persistent memory explicitly saved by the user | Planned for Sovereign |
| Project memory | Context associated with a specific project workspace | Planned for Sovereign |
| Local document ingestion | Processing user documents into searchable knowledge collections | Planned for Sovereign |
| Retrieval (RAG) | Retrieving relevant passages from knowledge collections at inference time | Planned for Sovereign |
| Knowledge collections | Structured indexed document sets owned by the user | Planned for Sovereign |
| Memory export | Exporting stored memory in a portable format | Planned for Sovereign |
| Memory deletion | Complete deletion of specific or all stored memory | Planned for Sovereign |
| Memory encryption | Encrypting stored memory at rest | Planned for Sovereign |

---

## Layer 7: Learning and Evaluation

The teacher-student learning pipeline and evaluation system are planned. No components in this
layer exist yet. This layer requires careful governance — see Principle 7 in `PRODUCT_PRINCIPLES.md`.

| Component | Description | Status |
|---|---|---|
| Synthetic example generation | Creating candidate training examples from agent interactions | Planned for Sovereign |
| Teacher LLM answers | Optional reference responses from external teacher models | Planned for Sovereign |
| Comparison and scoring | Automated comparison of student vs. teacher responses | Planned for Sovereign |
| Human review | Human evaluation of candidate training examples before approval | Planned for Sovereign |
| Dataset approval | Formal approval step before examples enter the training dataset | Planned for Sovereign |
| Fine-tuning pipeline | Applying approved training data to local models | Planned for Sovereign |
| Distillation pipeline | Transferring teacher model capability to local student models | Planned for Sovereign |
| Evaluation suite | Measuring model quality against defined criteria | Planned for Sovereign |
| Promotion | Deploying an improved model version after evaluation approval | Planned for Sovereign |
| Rollback | Reverting to a previous model version if quality regresses | Planned for Sovereign |

---

## Layer 8: Model Lab

The Model Lab preserves and exposes the ForgeMind Studio capabilities through the Sovereign
AI Studio interface. Existing ForgeMind capabilities are preserved as-is.

| Component | Description | Status |
|---|---|---|
| Dataset preparation and text cleaning | `src/data_prep.py` — full text discovery and cleaning pipeline | Existing in ForgeMind |
| Custom BPE tokenizer training | `src/tokenizer_train.py`, `src/tokenizer_io.py` | Existing in ForgeMind |
| Binary token shard generation | `src/shard_writer.py` | Existing in ForgeMind |
| NumPy memmap dataset loading | `src/dataset.py` | Existing in ForgeMind |
| Transformer model architecture | `src/model.py` — `LocalForgeSLM`, `LocalForgeConfig` | Existing in ForgeMind |
| Training loop | `src/train.py` — gradient accumulation, cosine LR, AMP | Existing in ForgeMind |
| Validation loop | `src/train.py` — periodic validation with overfitting detection | Existing in ForgeMind |
| Checkpoint save and load | `src/checkpoint.py` | Existing in ForgeMind |
| Resume training | `src/checkpoint.py` — `maybe_resume_training()` | Existing in ForgeMind |
| Local inference | `src/inference.py` — sampling controls, streaming, interactive mode | Existing in ForgeMind |
| Diagnostics and health checks | `src/diagnostics.py` | Existing in ForgeMind |
| Release preparation | `src/release_prep.py` | Existing in ForgeMind |
| Desktop Model Lab interface | Planned future integration of above into Sovereign desktop UI | Planned for Sovereign |

---

## Layer 9: Safety and Governance

Safety and governance components span the entire platform. Existing ForgeMind safety elements
are preserved. Sovereign-specific components are planned.

| Component | Description | Status |
|---|---|---|
| Secret and credential protection | No API keys or secrets in source code — confirmed in audit | Existing in ForgeMind |
| Tool permission system | Per-agent tool grants with least-privilege enforcement | Planned for Sovereign |
| Privacy policy enforcement | Blocking external transfers without user approval | Planned for Sovereign |
| Data transfer controls | User-controlled external provider policy and visibility | Planned for Sovereign |
| Audit history | Complete record of agent actions and policy applications | Planned for Sovereign |
| Emergency stop | Hard halt for all active agent activity | Planned for Sovereign |
| Prompt-injection defense | Input validation and instruction isolation for RAG and document workflows | Planned for Sovereign |
| High-risk domain policies | Restricted advisor mode for medical, legal, financial, and similar domains | Planned for Sovereign |
| Model quarantine | Ability to isolate and disable a specific model version | Planned for Sovereign |
| Agent disabling | Ability to disable individual agents without affecting others | Planned for Sovereign |

---

## Capability Status Vocabulary

All capability status labels in this document use only the following values:

| Status | Meaning |
|---|---|
| **Existing in ForgeMind** | Implemented, tested, and preserved in the ForgeMind Studio codebase |
| **Preserved legacy capability** | Existing ForgeMind functionality that must remain intact through migration |
| **Planned for Sovereign** | Specified for implementation in Sovereign AI Studio — not yet started |
| **Future research** | Under consideration for later phases — not yet specified |
| **Restricted future capability** | Planned with mandatory human oversight and risk controls |
| **Out of initial scope** | Explicitly excluded from the initial release scope |
| **Requires validation** | Cannot be confirmed until further testing or research |

Do not use **"completed"** for any Sovereign AI Studio capability. The Sovereign application
has not started implementation.

---

## Profession Map

The following table maps high-level profession families to their intended support mode,
risk level, and human review requirement. This is a strategic overview — not a requirements
specification. Detailed requirements belong to Phase 1 Step 4.

| Profession | Planned Support Mode | Risk Level | Human Review Required |
|---|---|---|---|
| Software development | Agent/copilot (Sovereign Coder) | Medium to high | Required for all code changes |
| Writing and publishing | Specialist assistant (Sovereign Writer) | Low to medium | User review before publication |
| Business and email | Specialist assistant (Sovereign Business) | Medium | Approval required for sending |
| Research and analysis | Research assistant (Sovereign Research) | Medium | Source verification by user |
| SEO and digital marketing | Specialist assistant (Sovereign Market) | Medium | Campaign execution approval |
| UI/UX and product design | Design copilot | Medium | User approval before handoff |
| Social media management | Controlled agent | Medium to high | Approval required for publishing |
| Audio and video | Workflow coordinator | Medium | Approval for editing and publishing |
| Education and tutoring | Tutor assistant | Medium | Educational oversight recommended |
| Finance and accounting | Restricted copilot | High | Qualified human review required |
| Legal documentation | Restricted document assistant | High | Lawyer review required |
| Healthcare administration | Restricted support assistant | High | Clinician review required |
| Cybersecurity (defensive) | Defensive analysis assistant | High | Authorization required |
| HR and recruitment | Advisory assistant | High | Human decision-maker required |
| Agriculture | Advisory assistant | Medium | Domain expert review |
| Government and public services | Advisory assistant | High | Human decision-maker required |
| Engineering and technical | Technical copilot | Medium to high | Engineer review required |
| E-commerce | Business assistant | Medium | Approval for customer-facing content |

This table is not exhaustive. Additional profession families may be added in later phases
through a formal scope review.
