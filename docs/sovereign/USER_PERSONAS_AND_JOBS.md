# Sovereign AI Studio User Personas and Jobs to Be Done

> **Document type:** User personas and jobs-to-be-done reference
> **Status:** Confirmed for Phase 1 Step 4
> **Note:** Personas describe types of users by need and behavior, not demographic profiles.
> No real personal data is included. Demographic details that do not affect product design
> are not invented.

---

## Personas

---

### Persona USR-P01: Local AI Developer

| Field | Value |
|---|---|
| **Persona ID** | USR-P01 |
| **Persona Name** | Local AI Developer |
| **Role** | Builds, tests, and evaluates local AI models and agent workflows |
| **Main Goals** | Experiment with local models, compare providers, develop agents, run training pipelines |
| **Main Problems** | No unified environment for model experiments; testing local vs. external requires multiple tools; training pipelines are fragmented; reproducibility is hard to maintain |
| **Typical Tasks** | Load and benchmark local models; compare local vs. external responses; run training jobs; inspect checkpoints; write and test agent prompts; integrate tools |
| **Privacy Expectations** | Requires local-only mode for sensitive research; does not want model outputs sent to external services without explicit configuration |
| **Technical Skill Level** | High — comfortable with CLI, Python, Git, model files, and log inspection |
| **Local Model Needs** | Full scratch-model workflow (NanoText-Core); quantized model loading; model profiling; checkpoint management |
| **External Provider Needs** | Optional — for comparison, teacher-model workflows, and difficult research tasks |
| **Relevant Agents** | Sovereign Coder, Sovereign Research, Sovereign Assistant |
| **Relevant Tools** | Terminal, Git, file tools, database tools |
| **Risks** | May accidentally expose sensitive research data if provider controls are not granular |
| **Success Indicators** | Can run complete Model Lab workflows; can compare model outputs side by side; can integrate new agents without breaking existing ones |
| **Primary Release Stage** | Internal Alpha (Step 63) for core developer tools; MVP (Step 70) for full agent support; Advanced (Step 93) for full Model Lab desktop integration |

---

### Persona USR-P02: Freelancer and Digital Professional

| Field | Value |
|---|---|
| **Persona ID** | USR-P02 |
| **Persona Name** | Freelancer and Digital Professional |
| **Role** | Produces content, manages client communication, and runs digital marketing workflows independently |
| **Main Goals** | Write high-quality content efficiently; manage client outreach; run SEO and marketing tasks; maintain local project organization |
| **Main Problems** | AI writing tools require cloud accounts; sensitive client information goes to external servers; no unified workspace for writing, research, and outreach; context is lost between sessions |
| **Typical Tasks** | Draft articles and blog posts; write outreach emails; build SEO briefs; organize research; manage client proposals; create marketing plans |
| **Privacy Expectations** | Does not want client names, project details, or draft content sent to external services by default; wants to control what is remembered |
| **Technical Skill Level** | Low to medium — uses software professionally but does not manage servers or write code |
| **Local Model Needs** | Capable writing model for daily tasks; works well without external providers |
| **External Provider Needs** | Optional — for complex research or unusually difficult writing tasks |
| **Relevant Agents** | Sovereign Writer, Sovereign Market, Sovereign Research, Sovereign Business |
| **Relevant Tools** | File tools, document tools, browser/research tools |
| **Risks** | May unknowingly share client data if external escalation is automatic |
| **Success Indicators** | Can complete a full article draft; can run a full SEO brief; can draft and review outreach emails; can work without a cloud account |
| **Primary Release Stage** | MVP (Step 70) |

---

### Persona USR-P03: Software Developer and Technical Builder

| Field | Value |
|---|---|
| **Persona ID** | USR-P03 |
| **Persona Name** | Software Developer and Technical Builder |
| **Role** | Builds software, manages repositories, writes documentation, and automates technical workflows |
| **Main Goals** | Accelerate code review and generation; diagnose errors; manage Git workflows with AI assistance; keep code changes controlled and reversible |
| **Main Problems** | AI coding tools often have unrestricted access or insufficient context; changes are hard to preview before applying; test execution is not integrated into AI workflows |
| **Typical Tasks** | Explain code sections; propose targeted changes; run approved tests; manage Git commits with review; generate documentation; diagnose errors |
| **Privacy Expectations** | Does not want proprietary code sent to external services without explicit permission per repository |
| **Technical Skill Level** | High — expert in code, Git, terminal, and testing |
| **Local Model Needs** | A capable local coding model; local inference for proprietary codebases |
| **External Provider Needs** | Optional — for complex refactors or architecture discussions on non-sensitive code |
| **Relevant Agents** | Sovereign Coder, Sovereign Assistant |
| **Relevant Tools** | Git tools, terminal sandbox, file tools |
| **Risks** | Proprietary code or secrets sent to external model without developer awareness |
| **Success Indicators** | Can review a code change, approve it, and see it applied; can run tests and get a report; can rollback a failed change |
| **Primary Release Stage** | MVP (Step 70) |

---

### Persona USR-P04: Student and AI Learner

| Field | Value |
|---|---|
| **Persona ID** | USR-P04 |
| **Persona Name** | Student and AI Learner |
| **Role** | Uses AI to learn, explore local models, and develop academic or personal projects |
| **Main Goals** | Understand how local AI models work; run training experiments safely; get academic assistance; learn without expensive cloud subscriptions |
| **Main Problems** | Cloud AI tools are expensive or require accounts; local model tooling is fragmented and technically demanding; no guided environment for model experiments |
| **Typical Tasks** | Run local model experiments; use the writing assistant for academic drafts; ask research questions; explore the Model Lab; review training logs |
| **Privacy Expectations** | Does not want academic work or personal experiments sent to external services automatically |
| **Technical Skill Level** | Low to medium — curious but not yet experienced with model training |
| **Local Model Needs** | Simple model loading and inference; guided Model Lab experience in later phases |
| **External Provider Needs** | Optional — for difficult questions when local model is insufficient |
| **Relevant Agents** | Sovereign Assistant, Sovereign Writer, Sovereign Research |
| **Relevant Tools** | File tools, document tools |
| **Risks** | May proceed with inaccurate AI responses without appropriate uncertainty signals |
| **Success Indicators** | Can load a local model and ask it questions; can complete an academic draft; can run a basic Model Lab experiment |
| **Primary Release Stage** | MVP (Step 70) for core features; Advanced (Step 93) for Model Lab interface |

---

### Persona USR-P05: Researcher and Knowledge Worker

| Field | Value |
|---|---|
| **Persona ID** | USR-P05 |
| **Persona Name** | Researcher and Knowledge Worker |
| **Role** | Synthesizes information from multiple sources, builds knowledge collections, and produces research outputs |
| **Main Goals** | Search and summarize large local document collections; compare sources; organize citations; maintain project-scoped memory |
| **Main Problems** | No local tool integrates document retrieval, summarization, and citation management; sensitive research documents cannot safely go to cloud services; context is lost between research sessions |
| **Typical Tasks** | Ingest research papers; ask questions against a document collection; compare summaries from multiple sources; organize references; maintain a project knowledge base |
| **Privacy Expectations** | Research documents (including unpublished work) must not leave the machine without explicit approval |
| **Technical Skill Level** | Medium — comfortable with document management and research tools but not with model training |
| **Local Model Needs** | Capable summarization and retrieval; accurate source attribution |
| **External Provider Needs** | Optional — for synthesis of very large source sets or complex analytical tasks |
| **Relevant Agents** | Sovereign Research, Sovereign Writer, Sovereign Assistant |
| **Relevant Tools** | Document tools, file tools, knowledge collection tools |
| **Risks** | Sensitive or unpublished research sent to external provider; AI synthesis presented as verified without source checking |
| **Success Indicators** | Can ingest a document collection; can ask accurate questions against it; can export citations; can maintain project memory across sessions |
| **Primary Release Stage** | MVP (Step 70) |

---

### Persona USR-P06: Small Business Operator

| Field | Value |
|---|---|
| **Persona ID** | USR-P06 |
| **Persona Name** | Small Business Operator |
| **Role** | Manages daily business communication, documentation, and marketing for a small organization |
| **Main Goals** | Produce professional business documents quickly; manage email communication with templates; plan and review marketing content; protect customer and business data |
| **Main Problems** | Business AI tools require sharing client and customer information with cloud services; no unified local workspace for business writing and planning; automation is all-or-nothing with no approval stage |
| **Typical Tasks** | Draft business proposals; write SOPs; prepare customer support responses; plan marketing campaigns; organize meeting notes; manage email templates |
| **Privacy Expectations** | Customer names, business financials, and internal documents must not go to external services by default |
| **Technical Skill Level** | Low to medium — uses business software proficiently but is not a developer |
| **Local Model Needs** | Reliable business writing; template management; works well locally |
| **External Provider Needs** | Optional — for complex tasks the local model cannot handle |
| **Relevant Agents** | Sovereign Business, Sovereign Market, Sovereign Writer, Sovereign Research |
| **Relevant Tools** | Document tools, email tools (with approval gate), file tools |
| **Risks** | Customer or business data in emails or documents sent to external provider without awareness |
| **Success Indicators** | Can draft a professional proposal; can produce a meeting summary; can plan a marketing campaign; never sends email without reviewing it first |
| **Primary Release Stage** | MVP (Step 70) |

---

### Persona USR-P07: Privacy-Conscious Power User

| Field | Value |
|---|---|
| **Persona ID** | USR-P07 |
| **Persona Name** | Privacy-Conscious Power User |
| **Role** | Uses AI tools extensively but requires full control over data, models, and network behavior |
| **Main Goals** | Operate entirely locally when needed; inspect what data leaves the machine; manage and delete stored context; choose specific models; review all agent actions |
| **Main Problems** | Mainstream AI tools offer no true local-only mode; memory and context are retained without explicit consent; network behavior is opaque; no per-tool permission controls |
| **Typical Tasks** | Enable local-only mode; review audit history; delete specific memory entries; inspect tool permissions; choose a specific local model; export project data |
| **Privacy Expectations** | Wants local-only mode as a first-class feature; wants full audit visibility; wants immediate data deletion |
| **Technical Skill Level** | High — power user who understands privacy, permissions, and network behavior |
| **Local Model Needs** | Must work fully offline without degraded functionality in local-only mode |
| **External Provider Needs** | Explicitly opt-in only — no default external calls |
| **Relevant Agents** | All agents, with granular permission controls |
| **Relevant Tools** | All tools, with per-tool permission visibility |
| **Risks** | False sense of privacy if local-only mode has gaps or unannounced background requests |
| **Success Indicators** | Can enable local-only mode; can verify no external requests occur; can delete all stored memory; can export all project data |
| **Primary Release Stage** | Alpha (Step 63) for local-only mode foundation; MVP (Step 70) for full controls |

---

## Jobs to Be Done

The following table defines the primary user jobs that Sovereign AI Studio must support.

| Job ID | Situation | Desired Action | Desired Outcome | Control Requirement | Release Stage |
|---|---|---|---|---|---|
| JOB-01 | When I need to complete a task using AI, | I want to run a capable local AI assistant, | so I can accomplish the task without sending data to external servers, | while controlling which model is used and what is remembered. | MVP |
| JOB-02 | When I have a complex or unfamiliar task, | I want to choose between local and external models explicitly, | so I can use the most suitable model while controlling data transfer, | while seeing clearly when external services are used. | Alpha |
| JOB-03 | When I have private documents relevant to my work, | I want to ask questions against those documents locally, | so I can extract useful information without the documents leaving my machine, | while controlling which agent can access them. | Alpha |
| JOB-04 | When I need domain-specific professional assistance, | I want to use a specialist agent focused on my professional task, | so I get more relevant and reliable help than a general-purpose model provides, | while understanding what the agent can and cannot do. | MVP |
| JOB-05 | When an agent proposes a consequential action, | I want to review the plan before it executes, | so I can approve, modify, or reject it before any irreversible change occurs, | while retaining full authority to stop the operation. | Alpha |
| JOB-06 | When an agent requests tool use or external transfer, | I want to approve or reject the specific action, | so no tool or external service runs without my explicit knowledge, | while understanding exactly what permission is being requested. | Alpha |
| JOB-07 | When important work has been completed by an agent, | I want to see which model, agent, tool, and policy handled it, | so I can audit the process and verify the outcome, | while being able to inspect the full action history. | Alpha |
| JOB-08 | When an agent is running a long operation, | I want to stop or cancel it at any time, | so I am never locked into a process I did not intend to complete, | while being confident that cancellation leaves no corrupted state. | Alpha |
| JOB-09 | When an agent has made unwanted changes to files or state, | I want to recover from those changes, | so I can restore my project to a known-good state, | while understanding exactly what changed and what was restored. | MVP |
| JOB-10 | When I want to use external AI services, | I want to manage which providers are configured and what costs apply, | so I stay within my budget and understand my provider usage, | while being able to disable all external providers instantly. | Alpha |
| JOB-11 | When I want to control what the platform remembers, | I want to manage, export, edit, and delete stored memory, | so I retain full control over my persistent context, | while being confident that deletion is immediate and complete. | Alpha |
| JOB-12 | When I want to build or test a local SLM, | I want to access the Model Lab with its full pipeline, | so I can prepare data, train, evaluate, and improve a scratch model, | while tracking every step and being able to roll back. | Advanced (Step 93) |
| JOB-13 | When I have a training corpus, | I want to prepare and evaluate it for model training, | so I can produce a clean, representative training dataset, | while maintaining full ownership of the data throughout. | Advanced (Step 93) |
| JOB-14 | When I want to improve a local model, | I want to use approved training examples through a governed workflow, | so the model improves on verified data with human oversight, | while being able to roll back any promotion. | Advanced (Step 93) |
| JOB-15 | When I use an external LLM for a difficult task, | I want to compare its output with my local model's output, | so I can evaluate local model quality and generate candidate training examples, | while controlling whether that comparison data enters a training pipeline. | Advanced (Step 93) |
| JOB-16 | When I need to improve a local model using approved examples, | I want to run a governed fine-tuning or distillation workflow, | so the model improves on approved data with clear evaluation results, | while being able to inspect, approve, and roll back every step. | Advanced (Step 93) |
| JOB-17 | When I want to work privately and offline, | I want to operate in local-only mode with no external requests, | so I am certain no data leaves my machine, | while retaining full capability for local-model workflows. | Alpha |
| JOB-18 | When I need to preserve or back up my work, | I want to export project data, memory, and model artifacts, | so I can recover from failures or transfer to another machine, | while controlling exactly what is exported and where it goes. | v1.0 |
