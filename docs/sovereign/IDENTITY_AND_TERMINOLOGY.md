# Sovereign AI Studio Identity and Terminology

> **Document type:** Official naming and terminology reference
> **Status:** Confirmed for Phase 1 Step 3
> **Purpose:** Ensure consistent, accurate naming across all Sovereign AI Studio documentation,
> code, and communication

---

## 1. Official Naming Hierarchy

### Sovereign AI Studio
The complete future platform. The official name for the local-first desktop AI work platform
being built in the 18-phase, 110-step roadmap. This name is confirmed and must not be replaced
with alternatives.

**Use:** When referring to the full platform, product, or project.
**Do not abbreviate to:** "Sovereign", "SAS", or any other short form without project-owner approval.

---

### Sovereign Core
The planned central orchestration and policy-control layer of Sovereign AI Studio.
Sovereign Core does not yet exist. It is a planned subsystem.

**Planned responsibilities include:** intent classification, task decomposition, agent selection,
model selection, tool selection, confidence evaluation, privacy policy enforcement, permission
checks, human approval routing, retry and recovery, rollback coordination, observability, and
audit history.

**Use:** When referring specifically to the orchestration and policy layer.
**Do not use as a synonym for:** the entire platform, the desktop application, or local models.

---

### ForgeMind Studio
The preserved legacy offline SLM toolkit. The existing Python and PyTorch developer tool for
preparing datasets, training tokenizers, generating shards, building and training scratch
Transformer models, running local inference, and performing diagnostics.

ForgeMind Studio is not deprecated. It is preserved as the technical foundation of the future
Sovereign Model Lab. Its source code, CLI behavior, config schemas, checkpoint formats, shard
formats, and tokenizer formats are protected by the compatibility contract in
`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`.

**Use:** When referring specifically to the existing offline SLM toolkit.
**Do not use as a synonym for:** Sovereign AI Studio or the full future platform.

---

### NanoText-Core
The scratch Transformer research engine inside ForgeMind Studio. NanoText-Core refers to the
full model-development pipeline: BPE tokenizer, token shards, decoder-only Transformer
architecture (`LocalForgeSLM`), training with cosine LR and gradient accumulation, validation,
checkpointing, local inference with sampling controls, and diagnostics.

**Use:** When referring specifically to the scratch-model research workflow or the model architecture.
**Do not use as a synonym for:** ForgeMind Studio as a whole, or Sovereign AI Studio.

---

### Sovereign Model Lab
The planned integration of ForgeMind Studio capabilities into the Sovereign AI Studio desktop
platform. The Sovereign Model Lab does not yet exist as a desktop feature. When implemented, it
will expose the full NanoText-Core research workflow through the Sovereign AI Studio interface.

**Use:** When referring to the planned desktop model-development area.
**Do not use as a synonym for:** ForgeMind Studio itself (which already exists as a CLI tool).

---

### Sovereign Assistant
General assistant specialist agent. One of the six initial MVP specialists. Planned.
Domain: General-purpose assistance, productivity, task management.
Risk level: Low to medium.

---

### Sovereign Coder
Coding and software-engineering specialist agent. One of the six initial MVP specialists. Planned.
Domain: Code generation, review, debugging, refactoring, documentation.
Risk level: Medium to high (code changes require review).

---

### Sovereign Writer
Writing and publishing specialist agent. One of the six initial MVP specialists. Planned.
Domain: Drafting, editing, proofreading, content structure, publishing preparation.
Risk level: Low to medium.

---

### Sovereign Business
Business, office, email, and workflow specialist agent. One of the six initial MVP specialists. Planned.
Domain: Email drafting, meeting notes, proposals, business documents, workflow organization.
Risk level: Medium (sending requires approval).

---

### Sovereign Research
Research, document analysis, and knowledge specialist agent. One of the six initial MVP
specialists. Planned.
Domain: Summarizing sources, literature review, fact extraction, citation assistance.
Risk level: Medium (source verification remains user responsibility).

---

### Sovereign Market
SEO and digital-marketing specialist agent. One of the six initial MVP specialists. Planned.
Domain: Keyword research, content briefs, SEO recommendations, campaign planning.
Risk level: Medium (campaign execution requires approval).

---

## 2. Terminology Definitions

**SLM (Small Language Model)**
A language model with a parameter count typically in the range of tens of millions to a few
billion, designed to run on consumer hardware. In this project, SLMs include NanoText-Core
scratch models and compatible open-weight models. SLMs are not expected to match frontier LLMs
on general benchmarks, but are appropriate for focused, local, private tasks.

**LLM (Large Language Model)**
A language model with a large parameter count, typically requiring significant compute
infrastructure to run at full precision. In this project, LLMs typically refer to external
provider models used as optional teachers, reviewers, or fallbacks. Local quantized models that
approach LLM-scale capability may be supported in future phases.

**Local model**
A model that runs entirely on the user's hardware — CPU, GPU, or Apple Silicon — without sending
data to external servers. Both NanoText-Core scratch models and practical open-weight models can
be local models.

**External provider**
A cloud-hosted LLM service accessed via API (for example, OpenAI, Anthropic, Google, or similar
services). External provider use is optional, configurable, and visible. Using an external
provider is not local processing.

**Teacher model**
An external or more capable model used to generate reference responses for evaluation and
training data purposes. In the teacher-student pipeline, the teacher's responses are compared
against local model responses and reviewed by a human before being approved as training examples.

**Student model**
The local model being trained or improved. In the teacher-student pipeline, the student model
is the target of fine-tuning or distillation based on approved, human-reviewed training data.

**Specialist agent**
An AI agent with a defined domain, bounded tool permissions, relevant system instructions, and
optional domain-specific knowledge. A specialist agent is not simply a model — it combines a
model with instructions, tool grants, evaluation criteria, and scope limitations.

**General assistant**
An agent or model configured for broad, multi-domain tasks without deep specialization. The
Sovereign Assistant is the planned general assistant specialist. General assistants should
acknowledge when a task falls outside their reliable scope.

**Tool**
A capability provided to an agent beyond text generation — for example, reading a file, running
a shell command, querying a database, performing a web search, or calling an API. Tools must
be explicitly permitted per agent.

**Tool permission**
A declared grant allowing a specific agent to use a specific tool within defined scope. Tool
permissions are the mechanism by which the least-privilege principle is enforced.

**Approval gate**
A point in a workflow where the system pauses and requires the user to review and explicitly
approve an action before it is executed. Approval gates are mandatory for consequential,
irreversible, or high-risk actions.

**Orchestrator**
A system component that receives a task or intent and coordinates which model, agent, or tool
should handle it under what policy. Sovereign Core is the planned orchestrator.

**Model profile**
A configuration that describes a specific model instance — its location, format, quantization,
capabilities, limitations, domain focus, and applicable tool permissions. Model profiles allow
the platform to manage multiple local models without hardcoding model paths in business logic.

**Adapter**
A lightweight modification applied on top of a base model to improve its performance for a
specific domain or task, without retraining the entire model from scratch. Common adapter
techniques include LoRA, QLoRA, and prefix tuning.

**LoRA (Low-Rank Adaptation)**
A parameter-efficient fine-tuning technique that adds a small number of trainable parameters
to a frozen base model. LoRA adapters can be applied and removed without changing the base model.

**QLoRA (Quantized Low-Rank Adaptation)**
A variant of LoRA that applies the adaptation to a quantized base model, reducing memory
requirements during fine-tuning. Used when full LoRA is too memory-intensive for available hardware.

**Distillation**
A training technique where a smaller student model is trained to reproduce the behavior of a
larger teacher model on specific tasks. Distillation can transfer capability from an external LLM
to a local SLM under governed, approved training conditions.

**RAG (Retrieval-Augmented Generation)**
A technique that supplements model generation with relevant documents or passages retrieved from
a knowledge collection at inference time. RAG allows a model to answer questions about information
it was not trained on, without retraining the model.

**Knowledge collection**
A structured set of documents, embeddings, or indexed content that an agent can retrieve from at
inference time. Knowledge collections are local, user-owned, and deletable.

**Conversation memory**
Short-term context retained within a single conversation session. Conversation memory ends when
the session ends unless the user explicitly saves specific content to long-term memory.

**Project memory**
Context and information associated with a specific project workspace, retained across sessions.
Project memory is opt-in and managed per project.

**Long-term memory**
Persistent memory retained across projects and sessions. Long-term memory is explicitly opt-in,
inspectable, editable, and deletable by the user.

**Model Lab**
Shorthand for the Sovereign Model Lab — the planned desktop integration of ForgeMind Studio
capabilities for scratch-model development, training, and evaluation.

**Checkpoint**
A saved snapshot of a model's weights and training state at a specific point in training. In
ForgeMind Studio, checkpoints include model weights, optimizer state, training metadata, and
config snapshots. Checkpoint formats are defined in `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`.

**Runtime**
The execution environment responsible for loading a model and running inference. In Sovereign
AI Studio, the local model runtime is a planned component that will manage model loading,
quantization, and inference for practical local models.

**Local-only mode**
An operating mode in which all processing occurs locally and no data is sent to external services,
regardless of provider configuration. Local-only mode is a planned feature of Sovereign AI Studio.

**Human-in-the-loop**
A system design where a human must review and approve significant or consequential actions before
they are executed. Human-in-the-loop design is a requirement for high-risk domains and consequential
automated actions in Sovereign AI Studio.

**Audit event**
A recorded entry in the audit history describing a specific action taken by an agent, model, or
tool — including what happened, when, which component was responsible, and what policy applied.

**Rollback**
The action of reverting a change made by an agent or automated process — for example, restoring
a file to its previous state, reverting a model to a previous version, or clearing a memory entry.

**Emergency stop**
A hard halt mechanism that immediately interrupts all active agent activity. Emergency stop is a
required safety control in Sovereign AI Studio.

**High-risk domain**
A professional domain where AI errors can cause significant harm to health, finances, legal
standing, safety, or civil rights. High-risk domains include medicine, law, finance, clinical
care, offensive cybersecurity, and similar areas. High-risk domain agents must be implemented as
restricted advisors with mandatory human oversight.

**Prompt injection**
An attack technique in which malicious content embedded in a document, retrieved text, or
external input attempts to override or manipulate an agent's instructions. Prompt injection is
a known risk in RAG and document-processing workflows.

**Data exfiltration**
The unauthorized transfer of sensitive user data from the local machine to an external destination.
Data exfiltration prevention is a core design requirement for Sovereign AI Studio.

**Provider gateway**
A planned abstraction layer that mediates communication between Sovereign Core and external LLM
providers. The provider gateway enforces policies, logs transfers, and allows providers to be
switched without changing core platform logic.

**Plugin**
A planned extension mechanism that allows third-party tools, agents, or integrations to be added
to Sovereign AI Studio through a defined interface. Plugin architecture details will be specified
in later phases.

**MCP (Model Context Protocol)**
An emerging protocol for communication between AI models and external tools or context sources.
Whether and how Sovereign AI Studio will implement MCP will be decided in a later architectural
phase. No MCP implementation exists in the current codebase.

---

## 3. Naming Rules

- Use **"Sovereign AI Studio"** when referring to the full future platform.
- Use **"ForgeMind Studio"** when referring to the existing legacy SLM toolkit.
- Use **"NanoText-Core"** when referring specifically to the scratch-model research engine.
- Use **"Sovereign Core"** when referring to the planned orchestration and policy layer.
- Use **"Sovereign Model Lab"** when referring to the planned desktop model-development area.
- Do not use these names interchangeably.
- Do not call an agent a model unless it is only a model with no instructions, tools, or scope.
- Do not call a model an agent unless instructions, tool permissions, and execution behavior exist.
- Do not describe external LLM use as local processing.
- Do not describe planned features as completed or existing.
- Do not label professional assistants as licensed professionals.
- Use consistent capitalization as shown in this document.
- Use "planned" for any Sovereign capability that does not yet exist.
- Use "preserved" or "existing" for ForgeMind Studio capabilities that have been verified.

---

## 4. Deprecated and Rejected Names

The following alternative names were considered during early exploration. They are not the
official project name and must not be used:

| Rejected name | Reason for rejection |
|---|---|
| `Sovereign` (standalone) | Too ambiguous without "AI Studio" |
| `SovereignForge` | Conflates Sovereign AI Studio and ForgeMind Studio |
| `AgentFoundry` | Does not reflect the platform's scope |
| `OmniForge` | Does not reflect local-first or specialist strategy |
| Any other exploratory alternative | Not confirmed by project-owner decision |

This table is a record for consistency purposes. It is not a trademark or legal claim.
