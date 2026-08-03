# Sovereign AI Studio — Master System Architecture

> **Status:** Blueprint — Phase 1 Step 5
> **Implementation:** Not started

---

## 1. Executive Architecture Summary

Sovereign AI Studio is a local-first, human-controlled AI work platform delivered as a
cross-platform desktop application. Its architecture coordinates a secure Electron desktop
shell, an isolated Python AI backend, local model runtimes, optional external LLM providers,
a specialist agent framework, a permission-controlled tool runtime, user-owned memory and
knowledge stores, and the preserved ForgeMind Studio Model Lab — all governed by Sovereign
Core, a decomposed orchestration and policy engine.

The architecture is designed to be modular, replaceable, and tested at every boundary.
No external service is mandatory. No backend port is exposed to the network. No secret ever
reaches the renderer process. No agent acts without explicit permission.

---

## 2. Architecture Goals

| Goal | Description |
|---|---|
| Local-first by default | Core features work offline without external services |
| Human authority | All consequential actions require explicit user approval |
| Defense in depth | Security enforced at every process and trust boundary |
| Provider neutrality | External LLMs are optional, replaceable, and isolated |
| Model Lab preservation | ForgeMind Studio remains functional behind a compatibility adapter |
| Modular expansion | Agents, tools, models, and plugins added without platform rebuild |
| Cross-platform portability | Core logic independent of Windows/macOS/Linux specifics |
| Testability at every boundary | All contracts have typed interfaces and test hooks |
| Honest observability | Audit and diagnostics without surveillance |

---

## 3. System Context Diagram

```mermaid
graph TB
    subgraph "User Environment"
        USER["👤 User"]
        LOCAL_FILES["📁 Local Files\n& Projects"]
        LOCAL_MODELS["🧠 Local Models\n(GGUF, SafeTensors)"]
        FORGEMIND["🔬 ForgeMind Studio\nNanoText-Core"]
    end

    subgraph "Sovereign AI Studio"
        DESKTOP["🖥️ Sovereign Desktop\n(Electron + React + TypeScript)"]
        BACKEND["⚙️ Sovereign Backend\n(Python + FastAPI-compatible)"]
        SOVEREIGN_CORE["🎯 Sovereign Core\n(Orchestrator + Policy)"]
        MODEL_RUNTIME["🔄 Model Runtime\n(Adapter Layer)"]
        MODEL_LAB["🔬 Model Lab\n(ForgeMind Adapter)"]
        TOOL_RUNTIME["🔧 Tool Runtime\n(Sandboxed Workers)"]
        MEMORY_STORE["💾 Memory & Knowledge\n(Local SQLite + Index)"]
        DB["🗄️ Local Database\n(SQLite)"]
        SECRETS["🔐 Secret Store\n(OS Credential Manager)"]
    end

    subgraph "Optional External"
        EXT_PROVIDER["☁️ External LLM Provider\n(Optional, user-configured)"]
    end

    USER -->|interacts with| DESKTOP
    DESKTOP <-->|typed preload bridge| BACKEND
    BACKEND --> SOVEREIGN_CORE
    SOVEREIGN_CORE --> MODEL_RUNTIME
    SOVEREIGN_CORE --> TOOL_RUNTIME
    SOVEREIGN_CORE --> MODEL_LAB
    SOVEREIGN_CORE --> MEMORY_STORE
    MODEL_RUNTIME -->|adapter| LOCAL_MODELS
    MODEL_LAB -->|compatibility adapter| FORGEMIND
    BACKEND --> DB
    BACKEND --> SECRETS
    LOCAL_FILES <-->|workspace-scoped| TOOL_RUNTIME
    MODEL_RUNTIME -->|policy-gated| EXT_PROVIDER
```

---

## 4. Process Architecture

Six logical processes form the platform. See `PROCESS_AND_TRUST_BOUNDARIES.md` for full detail.

| Process | Technology | Responsibility |
|---|---|---|
| Electron Main | Node.js + Electron | Desktop lifecycle, window management, backend process ownership, secure preload |
| Renderer | React + TypeScript (Vite) | UI, user interaction, view state, accessibility — no Node, no backend direct access |
| Python Backend | Python + FastAPI-compat | AI orchestration, models, agents, tools, memory, Model Lab, security policy |
| Model Runtime Workers | Python subprocess or thread pool | Local inference, embedding, NanoText-Core training — resource-isolated |
| Sandboxed Tool Workers | Isolated Python processes | Terminal, file, Git, browser, plugin execution with strict permission enforcement |
| External Providers | Cloud LLM APIs | Optional, policy-gated, isolated behind provider adapters |

---

## 5. Component Layers

```mermaid
graph LR
    subgraph "Desktop Layer"
        A["Electron Main\n(Node.js)"]
        B["Preload Bridge\n(Typed API)"]
        C["Renderer\n(React/TS)"]
    end

    subgraph "Backend Layer"
        D["API Gateway\n(FastAPI-compat)"]
        E["Sovereign Core\n(Orchestration)"]
        F["Agent Engine"]
        G["Model Runtime\nAdapter"]
        H["Tool Runtime"]
        I["Memory Service"]
        J["Job Manager"]
    end

    subgraph "Data Layer"
        K["SQLite\nApplication DB"]
        L["Secret Store\n(OS Credential)"]
        M["Artifact Store\n(Filesystem)"]
        N["Vector/RAG Index\n(Local)"]
    end

    subgraph "Integration Layer"
        O["Model Lab Adapter\n(ForgeMind)"]
        P["Provider Gateway\n(External LLMs)"]
    end

    C --> B --> A --> D
    D --> E --> F
    E --> G --> O
    G --> P
    E --> H
    E --> I
    E --> J
    F --> K
    I --> K
    I --> N
    J --> K
    G --> M
    A --> L
```

---

## 6. Key Data Flows

### 6.1 User Chat Request Flow

```mermaid
sequenceDiagram
    participant U as User
    participant R as Renderer
    participant P as Preload
    participant M as Electron Main
    participant B as Backend
    participant SC as Sovereign Core
    participant AG as Agent
    participant MR as Model Runtime

    U->>R: Submit message
    R->>P: typed request + requestId
    P->>M: validated command
    M->>B: authenticated HTTP + session token
    B->>SC: IntakeRequest
    SC->>SC: classify intent + check policy
    SC->>AG: dispatch to agent
    AG->>MR: generate(prompt, config)
    MR-->>AG: stream tokens
    AG-->>SC: stream results
    SC-->>B: stream response
    B-->>M: SSE stream
    M-->>P: forward stream
    P-->>R: typed stream events
    R-->>U: display tokens
```

### 6.2 Tool Approval Flow

```mermaid
sequenceDiagram
    participant AG as Agent
    participant SC as Sovereign Core (Policy)
    participant B as Backend
    participant M as Electron Main
    participant R as Renderer
    participant U as User
    participant TW as Tool Worker

    AG->>SC: requestTool(toolId, params)
    SC->>SC: check permission + risk level
    SC->>B: approvalRequired event
    B->>M: approval request
    M->>R: show approval dialog
    R->>U: display preview + approve/reject
    U->>R: approve
    R->>M: approval response
    M->>B: approved
    B->>SC: proceed
    SC->>TW: execute(toolId, params, workspaceScope)
    TW-->>SC: result + audit event
    SC-->>AG: tool result
```

---

## 7. Security Boundaries Summary

See `SECURITY_PRIVACY_AND_GOVERNANCE_ARCHITECTURE.md` and `PROCESS_AND_TRUST_BOUNDARIES.md` for full detail.

| Boundary | Rule |
|---|---|
| Renderer ↔ Backend | Renderer never communicates directly with the backend |
| Renderer access to secrets | Forbidden — secrets never cross into renderer process |
| Backend network binding | Loopback only (127.0.0.1), ephemeral port |
| External provider calls | Policy-gated, user-visible, local-only mode disables all |
| Tool execution | Workspace-scoped, permission-classified, approval-gated |
| ForgeMind access | Behind compatibility adapter — not directly exposed to agents |
| Plugin trust | Declared capabilities, sandboxed, audited, disableable |

---

## 8. Deployment Model

The platform runs entirely on the user's machine. No cloud infrastructure is required.

```
User's Machine
├── Sovereign Desktop (Electron App)
│   ├── Main Process (Node.js)
│   ├── Preload Bridge
│   └── Renderer (Chromium + React)
├── Sovereign Backend (Python — spawned by Electron Main)
│   ├── Sovereign Core
│   ├── Agent Engine
│   ├── Model Runtime Workers
│   └── Tool Workers
├── Local Storage
│   ├── SQLite Database(s)
│   ├── OS Credential Store (secrets)
│   └── Filesystem (models, artifacts, indexes)
└── Optional: External Provider API calls (user-configured, policy-gated)
```

---

## 9. Quality Attributes

| Attribute | Architectural Approach |
|---|---|
| Security | Context isolation, loopback-only backend, no secrets in renderer, permission-class tool system, prompt-injection defenses |
| Privacy | Local-only mode, explicit external transfer, memory user-controlled, no silent telemetry |
| Reliability | Job system with idempotent cancellation, recovery manager, no shared mutable state between agents |
| Recoverability | Rollback support for tool actions, model version rollback, state checkpoints for jobs |
| Modularity | Every component defined by interface contract, replaceable adapters for models/providers/storage |
| Testability | All boundaries typed and testable, adapter pattern enables mock injection |
| Replaceability | Model runtimes, vector stores, provider adapters, and tool workers are independently replaceable |
| Observability | Structured logs with correlation IDs, local metrics, audit store, no external analytics by default |
| Accessibility | React + typed component system enables WCAG compliance; focus management in Electron main |
| Performance | Streaming generation, job isolation prevents UI blocking, background worker model |
| Offline operation | Backend works without network, local models only, local-only mode blocks all external calls |
| Cross-platform | Core logic in Python (portable), platform adapters isolated, Electron handles OS differences |
| Maintainability | Dependency-direction rules, no circular dependencies, versioned schemas, ADR-documented decisions |
| Compatibility | ForgeMind adapter preserves all legacy formats; CLI preserved; config schemas protected |

---

## 10. Architecture Status

| Area | Status |
|---|---|
| Blueprint defined | Yes — Phase 1 Step 5 |
| Implementation started | No |
| Monorepo structure created | No (Phase 2 Step 7) |
| Desktop implementation | No (Phase 3) |
| Backend implementation | No (Phase 4) |
| Model runtime | No (Phase 5) |
| Agent framework | No (Phase 6) |
| ForgeMind migration | No (Phase 1 Step 6 plans it; implementation later) |

---

## 11. Future Validation Plan

| Validation Area | Planned Phase |
|---|---|
| Renderer isolation security test | Phase 3 |
| Backend loopback enforcement test | Phase 4 |
| Tool permission enforcement test | Phase 7 |
| Agent benchmark suite | Phase 10 |
| Provider isolation test | Phase 5 |
| Local-only mode network audit | Phase 10 |
| Cross-platform build verification | Phase 10 |
| Accessibility audit | Phase 17 |
| Threat model review | Phase 16 |
| Performance benchmarks | Phase 15+ |
