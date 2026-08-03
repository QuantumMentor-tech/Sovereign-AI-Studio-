# Process and Trust Boundaries

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Process List

### Process 1: Electron Main (Node.js)

**Trust level:** High — owns backend lifecycle and session credentials

**Responsibilities:**
- Application startup and shutdown
- Window creation, management, and lifecycle
- Spawning and terminating the Python backend process
- Holding the session authentication token (never passed to renderer)
- Registering the typed preload bridge
- Mediating native dialogs and file pickers (paths validated before use)
- Enforcing navigation restrictions (no external URLs in main window)
- OS-level integration (tray, notifications, deep links — validated)
- Application update orchestration
- Crash detection and renderer recovery

**Must NOT:**
- Contain AI business logic
- Expose unrestricted IPC channels
- Pass provider secrets to the renderer
- Allow the renderer to spawn processes

---

### Process 2: Renderer (Chromium + React + TypeScript)

**Trust level:** Lower — sandboxed, no Node access, no direct backend access

**Responsibilities:**
- UI rendering and user interaction
- View state management
- Accessibility implementation
- Displaying streaming output from the backend (via preload bridge)
- Showing approval dialogs with previews
- Model and agent selection interfaces
- Progress visualization
- Logs and reports display

**Must NOT:**
- Access Node.js APIs directly
- Communicate directly with the Python backend
- Receive or store provider API keys
- Access unrestricted filesystem paths
- Spawn processes
- Execute arbitrary code from external sources

---

### Process 3: Python Backend (FastAPI-compatible + Uvicorn)

**Trust level:** High — owns AI logic, but isolated from network

**Responsibilities:**
- Receiving authenticated requests from Electron main
- Running Sovereign Core (intent classification, planning, policy, routing)
- Managing agent lifecycle and execution
- Coordinating model runtimes (local and external)
- Tool coordination and audit
- Memory and knowledge services
- Job management and cancellation
- Model Lab integration via adapter
- Security policy enforcement
- Structured event streaming back to Electron main

**Must NOT:**
- Bind to any interface other than 127.0.0.1
- Accept requests without a valid session token
- Pass secrets back to the desktop in normal responses
- Start without being launched by Electron main
- Remain running after the desktop process closes

---

### Process 4: Model Runtime Workers (Python)

**Trust level:** Medium — resource-isolated from main backend

**Responsibilities:**
- Local model inference
- Embedding generation
- NanoText-Core scratch-model training jobs
- Model evaluation runs
- Resource-intensive tokenizer operations

**Isolation rationale:**
- GPU memory pressure should not crash the main backend
- Failed inference should not corrupt orchestration state
- Long-running training jobs run in background with cancellation

---

### Process 5: Sandboxed Tool Workers (Python processes)

**Trust level:** Low — minimal permissions, declared scope only

**Responsibilities:**
- Terminal command execution (restricted scope)
- File modifications (workspace-bound)
- Git operations (approved repo scope)
- Browser/web automation (declared scope)
- Document conversion
- Plugin execution

**Isolation rationale:**
- A compromised or misbehaving tool must not affect the backend
- Process-level isolation is the strongest available boundary
- Each worker receives only the declared inputs; no backend internals

---

### Process 6: External Provider Services (Cloud)

**Trust level:** Untrusted — outside the local trust boundary entirely

**Responsibilities (from platform's perspective):**
- Receiving policy-compliant, minimized requests
- Returning text responses

**Rules:**
- All requests pass through the Policy Engine before dispatch
- Provider responses are treated as untrusted external input
- Rate limits, cost, and usage are recorded
- Local-only mode blocks all external calls unconditionally

---

## 2. Trust Zones

### Trust Zone A — User and Approved Local Workspace
Contains: user actions, approved project files, approved documents, local model files, approved datasets
**Boundary rule:** Files only accessed with explicit agent permission + workspace scope

### Trust Zone B — Sovereign Desktop
Contains: Electron main, preload bridge, renderer
**Sub-zones:** Renderer is less trusted than Electron main
**Boundary rule:** Renderer communicates only through the typed preload bridge

### Trust Zone C — Sovereign Backend
Contains: orchestrator, policy engine, model adapters, agent engine, job manager, memory services, database
**Boundary rule:** Accessible only from Electron main via authenticated loopback connection

### Trust Zone D — Tool Sandbox
Contains: terminal workers, file workers, browser workers, plugin workers
**Boundary rule:** Each worker receives only declared inputs; no backend internals exposed

### Trust Zone E — Legacy Model Lab
Contains: ForgeMind Studio modules, NanoText-Core, datasets, tokenizers, shards, checkpoints, training jobs
**Boundary rule:** Access only through the ForgeMind Compatibility Adapter; no direct agent access

### Trust Zone F — External Providers
Contains: cloud LLM APIs, search services, remote model endpoints
**Boundary rule:** All responses treated as untrusted; policy check required before every request; blocked in local-only mode

### Trust Zone G — Third-Party Plugins
Contains: plugin workers declared by plugin manifests
**Boundary rule:** Sandboxed, declared capabilities only, user-approved, audited, independently disableable

---

## 3. Authentication and Authorization

### Session Token
- Generated by Electron main at application launch
- Randomly generated, sufficient entropy
- Known only to Electron main and the Python backend
- Never passed to the renderer
- Never written to normal application logs
- Required header on every backend request
- Invalidated when the desktop closes
- Backend rejects requests without a valid token

### Tool Authorization
- Each tool execution requires permission classification check
- High-risk or write operations require explicit user approval
- Approval decision recorded in audit store

### External Provider Authorization
- Provider credentials stored in OS credential manager
- Never passed to renderer
- Usage policy checked before each provider call
- Local-only mode bypasses all credentials and blocks all calls

---

## 4. Failure Isolation Rules

| Failure | Expected Isolation |
|---|---|
| Renderer crash | Electron main recovers renderer; backend continues |
| Backend crash | Electron main detects health failure; attempts restart; shows error to user |
| Model runtime worker crash | Job fails cleanly; backend not affected; error logged |
| Tool worker crash | Tool task fails; rollback if supported; agent receives error result |
| External provider timeout | Provider adapter returns error; fallback attempted if configured; user informed |
| Plugin failure | Plugin worker terminated; main platform unaffected |
| Database write failure | Transaction rolled back; no partial state committed |

---

## 5. Attack Surface Notes

| Surface | Risk | Mitigation |
|---|---|---|
| Renderer process | XSS, malicious content injection | Context isolation, CSP, no Node access, preload allowlist |
| Preload bridge | Overly broad IPC exposure | Named typed commands only, input validation, no `ipcRenderer.send` passthrough |
| Backend HTTP endpoint | Unauthorized access | Loopback-only binding, session token, no public binding |
| Tool workers | Command injection, file escape | Command policy evaluation, workspace scope, process isolation |
| External provider responses | Prompt injection, data exfiltration | Response validation, content classification, no auto-training |
| Plugin workers | Capability abuse | Declared capability manifest, sandboxed execution, audit log |
| ForgeMind checkpoint loading | Unsafe pickle deserialization | `weights_only=True` in future code; documented as known risk SEC-01/SEC-02 |
| Session token | Token interception | Never in logs, never in renderer, process-level protection |
