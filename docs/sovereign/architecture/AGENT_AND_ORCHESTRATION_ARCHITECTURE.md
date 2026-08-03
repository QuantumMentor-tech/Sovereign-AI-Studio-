# Agent and Orchestration Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Sovereign Core Overview

Sovereign Core is not a single class. It is a group of coordinated, replaceable services
that together handle intent classification, planning, policy enforcement, routing,
execution, validation, and recovery.

```mermaid
graph TB
    subgraph "Sovereign Core"
        RI["Request Intake"]
        IC["Intent Classifier"]
        PL["Planner"]
        PE["Policy Engine"]
        RT["Router"]
        CE["Confidence Evaluator"]
        EX["Executor"]
        VA["Validator"]
        RM["Recovery Manager"]
        AR["Audit Recorder"]
    end

    USER["User Request"] --> RI
    RI --> IC --> PL --> PE --> RT --> EX
    RT --> CE --> EX
    EX --> VA
    VA -->|passed| RESULT["Result to User"]
    VA -->|needs review| PE
    EX -->|failure| RM
    RM --> AR
    EX --> AR
    PE --> AR
```

---

## 2. Sovereign Core Service Contracts

### 2.1 Request Intake
- Normalize the user's request into a structured `IntakeRequest`
- Attach session ID, workspace ID, user preferences
- Classify data sensitivity (contains PII / code / documents / credentials)
- Determine interaction mode (chat / agent workflow / model lab operation)

### 2.2 Intent Classifier
- Determine task type (coding / writing / research / business / general / model lab)
- Estimate risk level (read-only / local write / external transfer / destructive)
- Select 1–3 candidate agents
- Return `IntentResult` with agent candidates and confidence scores

### 2.3 Planner
- Produce a structured `TaskPlan` with:
  - Ordered steps
  - Approval-required markers on consequential steps
  - Step dependencies
  - Expected output for each step
  - Rollback requirements per step
- Plans must be serializable (stored with the job for recovery)

### 2.4 Policy Engine
- Evaluate the `TaskPlan` against:
  - Local-only mode setting (blocks all external calls if enabled)
  - Tool permissions for selected agent
  - High-risk domain restrictions
  - Memory access policy
  - Data-transfer policy
  - User approval configuration
- Return `PolicyDecision`: approved, modified, or blocked with reason

### 2.5 Router
- Select the best available execution path:
  - Agent to handle the task
  - Local model profile to use
  - External model (if local unavailable and policy permits)
  - Tools required
  - Knowledge collections to retrieve from
- Prioritize local execution unless policy permits external

### 2.6 Confidence Evaluator
- Assess model output signals for uncertainty
- Detect when a task exceeds agent or model capability
- Request approved fallback (different model or external model)
- Record escalation reason in audit log
- Never silently produce low-confidence responses for high-risk tasks

### 2.7 Executor
- Run `TaskPlan` steps in sequence
- Track job state: preparing → running → awaiting approval → running → validating
- Pause before approval-required steps and emit approval request event
- Resume after approval received
- Invoke model runtime for generation steps
- Invoke tool worker for tool steps
- Emit progress events throughout
- Handle retry for recoverable transient failures

### 2.8 Validator
- Validate output structure against expected output schema
- Verify source attribution requirements (Research agent must cite sources)
- Confirm permission compliance (no unrequested external calls occurred)
- Check completion criteria
- Request human review for high-risk domain outputs

### 2.9 Recovery Manager
- Detect partial execution failure
- Stop dependent steps
- Identify rollback-capable completed steps
- Invoke rollback for each supported step
- Preserve logs, audit events, and partial results
- Produce clear explanation of recovery state for user

### 2.10 Audit Recorder
- Record all significant events:
  - Request received
  - Agent selected
  - Model selected
  - Tool invoked (with permission record)
  - Approval decision
  - External transfer (provider, data categories, approval)
  - Validation result
  - Failure and recovery
  - Rollback
- Store in audit store (not mixed with app state)
- Never store full prompt/response content unless user's policy allows it

---

## 3. Agent Manifest Structure

Every agent is defined by a versioned manifest package. No agent hard-codes behavior.

```
agent_manifest = {
  "agent_id": "sovereign.coder",
  "display_name": "Sovereign Coder",
  "description": "...",
  "domain": "software_development",
  "version": "1.0.0",
  "status": "planned",
  "compatibility_version": "1",
  "system_instructions": "[path to instructions file]",
  "supported_intents": ["explain_code", "propose_change", "run_tests", "git_workflow"],
  "required_tools": ["file.read", "git.read"],
  "optional_tools": ["file.write", "git.write", "terminal.sandboxed", "file.destructive.with_approval"],
  "default_model_profile": "sovereign-coder-default",
  "fallback_model_profile": "sovereign-assistant-default",
  "memory_policy": { "conversation": true, "long_term": false, "project": true },
  "knowledge_policy": { "project_docs": true, "web": false },
  "approval_policy": { "file_write": true, "git_commit": true, "terminal": true },
  "risk_level": "medium_to_high",
  "output_schemas": ["code_change_report", "test_results"],
  "evaluation_suite": "sovereign.coder.eval",
  "high_risk_domain": false
}
```

---

## 4. Agent Execution States

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Planning : task dispatched
    Planning --> AwaitingApproval : plan requires approval
    AwaitingApproval --> Running : approved
    AwaitingApproval --> Cancelled : rejected
    Planning --> Running : no approval needed
    Running --> WaitingForTool : tool invoked
    WaitingForTool --> Running : tool result received
    Running --> WaitingForModel : model generation
    WaitingForModel --> Running : model result received
    Running --> Validating : steps complete
    Validating --> Completed : validation passes
    Validating --> PartiallyCompleted : partial completion accepted
    Running --> Cancelled : cancellation requested
    Running --> Failed : unrecoverable error
    Failed --> RolledBack : rollback complete
    Running --> Blocked : dependency blocked
```

---

## 5. Initial Agent Registry (Placeholder Manifests)

| Agent ID | Domain | MVP Required | Risk Level | Approval Required |
|---|---|---|---|---|
| `sovereign.assistant` | General | Yes | Low-Medium | For consequential actions |
| `sovereign.coder` | Software development | Yes | Medium-High | All file changes, Git ops |
| `sovereign.writer` | Content creation | Yes | Low-Medium | Before publication |
| `sovereign.business` | Business documents | Yes | Medium | Before sending email |
| `sovereign.research` | Research and knowledge | Yes | Medium | Source verification by user |
| `sovereign.market` | SEO and marketing | Yes | Medium | Before any publishing |

---

## 6. Agent Isolation Rules

An agent instance must receive ONLY:
- The user's current request context
- Approved memory entries (not all memory)
- Approved knowledge collections (not all knowledge)
- Declared tool grants (not all tools)
- Approved model access (not all models)
- Approved workspace scope (not all files)

Agents must NOT:
- Access other agents' memory or working state
- Bypass policy engine decisions
- Self-grant additional tool permissions
- Spawn other agents without Sovereign Core coordination
- Access filesystem paths outside declared workspace scope
