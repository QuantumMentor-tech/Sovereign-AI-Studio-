# Component and Service Catalog

> **Status:** Blueprint — Phase 1 Step 5
> All components are planned unless marked "Existing in ForgeMind"

---

## Component ID Format: `SVC-<LAYER>-<NUMBER>`

Layers: DSK Desktop | BCK Backend | MDL Model | AGT Agent | TLS Tools | MEM Memory | DAT Data | SEC Security | INT Integration | INF Infrastructure

---

## Desktop Layer

| ID | Name | Responsibility | Inputs | Outputs | Dependencies | Owner Phase |
|---|---|---|---|---|---|---|
| SVC-DSK-001 | Electron Main | Desktop lifecycle, window mgmt, backend process ownership, session token | OS events, user actions, preload commands | Window state, backend requests, native dialogs | Node.js, Electron | Phase 3 |
| SVC-DSK-002 | Preload Bridge | Typed IPC allowlist between renderer and main | Renderer typed requests | Validated commands to main, typed events to renderer | Electron contextBridge | Phase 3 |
| SVC-DSK-003 | React Renderer | UI, user interaction, view state, accessibility | User input, typed events from bridge | Typed API calls to bridge, visual output | React, TypeScript, Vite | Phase 3 |
| SVC-DSK-004 | Design System | Reusable UI component library with accessibility | Component props | Rendered accessible components | React, design tokens | Phase 3 |
| SVC-DSK-005 | Monaco Editor Integration | Code-focused workspace editor | File content, language config | Edit events, diff views | Monaco Editor | Phase 6 |

---

## Backend Layer

| ID | Name | Responsibility | Inputs | Outputs | Dependencies | Owner Phase |
|---|---|---|---|---|---|---|
| SVC-BCK-001 | API Gateway | Route authenticated requests, validate tokens, normalize errors | HTTP requests from Electron main | Routed requests to backend services | FastAPI-compat, Pydantic | Phase 4 |
| SVC-BCK-002 | Request Intake | Normalize request, attach session/workspace context, classify data sensitivity | Raw request | Normalized IntakeRequest | Session store, workspace service | Phase 4 |
| SVC-BCK-003 | Intent Classifier | Determine task type, estimate risk, select candidate agents | IntakeRequest | IntentResult with agent candidates | NLP/classification model | Phase 6 |
| SVC-BCK-004 | Planner | Produce structured task plan with approval points and rollback requirements | IntentResult | TaskPlan | Agent registry | Phase 6 |
| SVC-BCK-005 | Policy Engine | Enforce local-only mode, tool permissions, high-risk restrictions, memory policies | TaskPlan + context | PolicyDecision | Config service, permission store | Phase 4 |
| SVC-BCK-006 | Router | Select agent, local model, external model, tool, or knowledge collection | PolicyDecision + TaskPlan | RouterDecision | Model registry, agent registry, provider gateway | Phase 6 |
| SVC-BCK-007 | Confidence Evaluator | Assess model confidence, detect missing capability, request fallback | Model output | ConfidenceResult | Model adapter | Phase 8 |
| SVC-BCK-008 | Executor | Run plan steps, track state, pause for approvals, invoke models and tools | RouterDecision + TaskPlan | ExecutionResult stream | Agent engine, model runtime, tool runtime | Phase 6 |
| SVC-BCK-009 | Validator | Validate output format, source requirements, permission compliance | ExecutionResult | ValidationResult | Schema definitions | Phase 6 |
| SVC-BCK-010 | Recovery Manager | Detect partial failure, roll back supported changes, preserve logs | Failure event | RecoveryResult | Job manager, tool workers | Phase 7 |
| SVC-BCK-011 | Audit Recorder | Record all significant events (requests, approvals, tools, transfers, failures) | Platform events | Audit records | Audit store | Phase 4 |
| SVC-BCK-012 | Job Manager | Persistent job lifecycle management, cancellation, progress | Job creation requests | Job state updates, progress events | SQLite, worker pool | Phase 4 |
| SVC-BCK-013 | Health Monitor | Backend readiness, model availability, worker health | Internal probes | Health response | All services | Phase 4 |

---

## Model Layer

| ID | Name | Responsibility | Inputs | Outputs | Dependencies | Owner Phase |
|---|---|---|---|---|---|---|
| SVC-MDL-001 | Model Registry | Register, validate, track, and report on available models | Model metadata | Registry records | SQLite | Phase 5 |
| SVC-MDL-002 | Model Runtime Adapter | Neutral interface: load, generate, stream, cancel, count tokens | Model ID, generation request | Stream of tokens, metadata | Runtime implementations | Phase 5 |
| SVC-MDL-003 | Local Runtime (llama.cpp-compat) | GGUF model loading and inference | Model path, generation config | Token stream | llama.cpp-compatible library | Phase 5 |
| SVC-MDL-004 | Local Runtime (Transformers-compat) | HuggingFace-compatible model loading | Model path, config | Token stream | Transformers library | Phase 5 |
| SVC-MDL-005 | NanoText-Core Runtime | ForgeMind PyTorch model loading and inference | Checkpoint path, config | Token stream | ForgeMind compatibility adapter | Phase 14 |
| SVC-MDL-006 | Embedding Adapter | Generate local embeddings | Text chunks | Embedding vectors | Local embedding model | Phase 8 |
| SVC-MDL-007 | Provider Gateway | Dispatch requests to external LLMs under policy | PolicyCompliantRequest | External response stream | Provider adapters | Phase 5 |
| SVC-MDL-008 | Provider Adapter (OpenAI-compat) | OpenAI and compatible API integration | Provider request | Normalized response | OpenAI-compatible HTTP | Phase 5 |
| SVC-MDL-009 | Model Profile Store | Store and retrieve model profile definitions | Profile CRUD | Model profile records | SQLite | Phase 5 |

---

## Agent Layer

| ID | Name | Responsibility | Inputs | Outputs | Dependencies | Owner Phase |
|---|---|---|---|---|---|---|
| SVC-AGT-001 | Agent Registry | Store and retrieve agent manifests, capabilities, and status | Manifest CRUD | Agent records | SQLite | Phase 6 |
| SVC-AGT-002 | Agent Engine | Load and run agents according to manifests | RouterDecision, AgentManifest | Agent execution stream | Executor, model runtime, tool runtime | Phase 6 |
| SVC-AGT-003 | Sovereign Assistant | General assistant — intent classification, routing, planning, summarization | User request | Routed or answered request | Model runtime, Sovereign Core | Phase 11 |
| SVC-AGT-004 | Sovereign Coder | Code inspection, proposal, editing, testing, Git | Code task | Code change with report | Git tools, file tools, terminal, model runtime | Phase 11 |
| SVC-AGT-005 | Sovereign Writer | Drafting, editing, email, content | Writing task | Drafted or edited content | Model runtime, file tools | Phase 11 |
| SVC-AGT-006 | Sovereign Business | Email, proposals, SOPs, meeting summaries | Business task | Business document draft | Model runtime, email tool | Phase 11 |
| SVC-AGT-007 | Sovereign Research | Document analysis, retrieval, citation, knowledge collection | Research task | Summary with citations | RAG service, model runtime | Phase 11 |
| SVC-AGT-008 | Sovereign Market | SEO briefs, keyword research, marketing plans | Marketing task | Marketing content | Model runtime, research tools | Phase 11 |

---

## Tool Layer

| ID | Name | Responsibility | Owner Phase |
|---|---|---|---|
| SVC-TLS-001 | Tool Registry | Register tools, enforce permission classes, report availability | Phase 7 |
| SVC-TLS-002 | File Tool (read) | Read files within approved workspace scope | Phase 7 |
| SVC-TLS-003 | File Tool (write) | Create, modify, rename, move files with approval gate | Phase 7 |
| SVC-TLS-004 | File Tool (destructive) | Delete, restore files with explicit approval | Phase 7 |
| SVC-TLS-005 | Terminal Worker | Execute approved commands in sandboxed scope | Phase 7 |
| SVC-TLS-006 | Git Tool (read) | Status, diff, log, branch list | Phase 7 |
| SVC-TLS-007 | Git Tool (write) | Stage, commit, branch creation with approval | Phase 7 |
| SVC-TLS-008 | Git Tool (risky) | Merge, rebase, reset, push with explicit approval | Phase 7 |
| SVC-TLS-009 | Research Tool | Web search and page retrieval with declared scope | Phase 8 |
| SVC-TLS-010 | Document Tool | Read, create, convert structured documents | Phase 8 |
| SVC-TLS-011 | Email Tool (draft) | Draft email content | Phase 11 |
| SVC-TLS-012 | Email Tool (send) | Send email with explicit approval gate | Phase 11 |
| SVC-TLS-013 | Plugin Host | Load and run approved plugins in isolated worker | Phase 13 |
| SVC-TLS-014 | MCP Adapter | Connect to approved MCP servers under declared permissions | Phase 13 |

---

## Memory and Knowledge Layer

| ID | Name | Responsibility | Owner Phase |
|---|---|---|---|
| SVC-MEM-001 | Conversation Memory | Short-lived session context | Phase 8 |
| SVC-MEM-002 | Long-Term Memory | User-approved persistent facts and preferences | Phase 8 |
| SVC-MEM-003 | Project Memory | Project-scoped decisions, status, architecture | Phase 8 |
| SVC-MEM-004 | Agent Working Memory | Temporary per-workflow state | Phase 8 |
| SVC-MEM-005 | Knowledge Ingestion | Document intake, chunking, classification, indexing | Phase 8 |
| SVC-MEM-006 | Retrieval Service | Hybrid keyword + vector search, reranking, citation | Phase 8 |
| SVC-MEM-007 | Memory Management API | Inspect, edit, export, delete memory | Phase 8 |
| SVC-MEM-008 | Vector Index Adapter | Local file-based or SQLite-compatible vector storage | Phase 8 |

---

## Data Layer

| ID | Name | Responsibility | Owner Phase |
|---|---|---|---|
| SVC-DAT-001 | Application Database | SQLite application state, migrations, transactions | Phase 4 |
| SVC-DAT-002 | Secret Store | OS credential manager or encrypted fallback | Phase 4 |
| SVC-DAT-003 | Artifact Store | Filesystem model files, checkpoints, indexes | Phase 4 |
| SVC-DAT-004 | Audit Store | Separate audit metadata, not mixed with app state | Phase 4 |
| SVC-DAT-005 | Cache Store | Rebuildable, size-limited, evictable temporary data | Phase 4 |
| SVC-DAT-006 | Migration Engine | Versioned schema migrations, idempotent, testable | Phase 4 |
| SVC-DAT-007 | Backup Service | User-initiated backup with encryption option | Phase 18 |

---

## Integration Layer

| ID | Name | Responsibility | Owner Phase |
|---|---|---|---|
| SVC-INT-001 | ForgeMind Compatibility Adapter | Wrap ForgeMind modules behind stable API for Sovereign | Phase 14 |
| SVC-INT-002 | Model Lab API | Desktop-to-adapter bridge for ForgeMind operations | Phase 14 |
| SVC-INT-003 | Legacy CLI Coexistence | Preserve ForgeMind CLI unchanged; no CLI command removal | Phase 1 Step 6 planning |

---

## Security Layer

| ID | Name | Responsibility | Owner Phase |
|---|---|---|---|
| SVC-SEC-001 | Session Token Manager | Generate, store, validate, and invalidate session tokens | Phase 4 |
| SVC-SEC-002 | Content Security Policy | Electron CSP enforcement for renderer | Phase 3 |
| SVC-SEC-003 | Navigation Guard | Block external navigation in renderer | Phase 3 |
| SVC-SEC-004 | Prompt Injection Detector | Flag and quarantine potentially injected instructions | Phase 9 |
| SVC-SEC-005 | Data Exfiltration Guard | Detect and block unapproved external data transfers | Phase 9 |
| SVC-SEC-006 | Permission Registry | Store and enforce per-agent, per-tool permission grants | Phase 7 |
| SVC-SEC-007 | Emergency Stop | Halt all agent and tool activity unconditionally | Phase 10 |
