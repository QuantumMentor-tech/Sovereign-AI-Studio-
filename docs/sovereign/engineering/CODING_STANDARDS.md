# Sovereign AI Studio Coding Standards

> **Status:** Defined — Phase 2 Step 8 | AI agent governance added Phase 2 Step 9
> **Enforcement:** Documented but not yet enforced by tooling (tooling configured in later steps)
> **Applies to:** All future Sovereign AI Studio implementation

> **AI Coding Agents:** All AI coding agents working in this repository must read and follow
> [`AGENTS.md`](../../AGENTS.md) before any repository work. Role-specific protocols are in
> [`docs/sovereign/engineering/ai-agents/`](ai-agents/). These standards are enforced through
> code review and agent protocols, not yet through automated tooling.

---

## 1. Universal Engineering Principles

These principles apply to every component, every language, every layer.

### 1.1 Correctness Before Convenience

Code must be correct, testable, and understandable before being optimized for speed of
implementation. A fast-to-write module that hides failures, skips validation, or breaks under
edge cases is worse than a slower-to-write one that handles all cases correctly.

### 1.2 Small, Reviewable Changes

Each implementation step must remain limited to its approved scope.
- One logical purpose per commit
- No mixed-purpose changes (refactor + feature + test + fix in one commit)
- Each change must be reviewable in a reasonable time
- Changes that require reviewing 20+ files together signal a scope problem

### 1.3 Preserve Working Behavior

Do not rewrite stable, tested code without:
- A clear stated benefit that could not be achieved by smaller change
- Tests covering the rewritten behavior before and after
- Compatibility review confirming no external behavior changes
- Rollback plan if the rewrite introduces regressions
- Explicit approval

This applies especially to ForgeMind Studio modules during migration.

### 1.4 Explicit Is Better Than Hidden

Avoid:
- Hidden global state that changes behavior unexpectedly
- Hidden network calls inside functions that appear local
- Hidden retries that silently repeat failing operations
- Hidden file writes inside functions named for computation
- Hidden model downloads triggered by inference
- Hidden database schema mutations on startup
- Hidden telemetry or analytics calls
- Hidden side effects from imports

Every significant external action must be traceable to an explicit call.

### 1.5 Fail Safely

Failures must:
- Preserve user data and project state
- Produce actionable, user-safe error messages
- Avoid exposing secrets, tokens, or internal paths in user-visible messages
- Avoid partial destructive changes (either fully succeed or fully roll back)
- Support retry where the failure is transient
- Support rollback where the failure is after a write

### 1.6 Security Is a Boundary Concern

Security must be enforced at every process and trust boundary:
- Renderer ↔ preload bridge
- Preload ↔ Electron main
- Electron main ↔ Python backend
- Backend API ↔ domain services
- Domain logic ↔ provider adapters
- Domain logic ↔ tool workers
- Database access paths
- Plugin boundaries

Do not rely only on UI controls to enforce security.

### 1.7 Privacy by Default

Local-only mode must be architecturally enforceable, not just a UI checkbox.
- All external network calls must pass through the Policy Engine
- User data must not leave the machine without visible, explicit permission
- Memory and conversation data must not automatically become training data

### 1.8 Tests Are Product Code

- Tests must not be deleted or weakened to make a change pass
- Tests must be reviewed with the same rigor as production code
- A deleted test is a broken guarantee
- A weakened assertion is a hidden regression

### 1.9 UI/UX Is a Contract

- Visual consistency, keyboard accessibility, focus states, responsive behavior,
  and interaction states must be protected through tests and design-system rules
- UI changes require visual regression baselines
- Breaking the UI is a regression, not cosmetic debt

### 1.10 Honest Capability Claims

Do not claim a feature is implemented until it is:
- Coded and passing tests
- Documented with its actual behavior and limitations
- Verified through the completion-report process
- Accepted by independent review

"Works on my machine" and "should work" are not acceptance criteria.

---

## 2. Naming Conventions

### 2.1 General Rules

Names must be:
- Descriptive of what the thing does or is
- Consistent within and across layers
- Domain-specific (use the product's vocabulary, not generic terms)
- Free of vague abbreviations
- Free of unexplained acronyms
- Stable across layers (the same concept uses the same name everywhere)

**Avoid these names without a narrow, documented meaning:**

`data` `manager` `helper` `util` `misc` `temp` `new` `final` `thing` `process`

### 2.2 Python Naming

| Symbol type | Convention | Example |
|---|---|---|
| Modules | `snake_case.py` | `model_adapter.py` |
| Packages | `snake_case` | `sovereign/core/` |
| Functions | `snake_case` | `load_checkpoint()` |
| Variables | `snake_case` | `checkpoint_path` |
| Classes | `PascalCase` | `ModelRuntimeAdapter` |
| Exceptions | `PascalCase` + `Error` | `CheckpointLoadError` |
| Constants | `UPPER_SNAKE_CASE` | `DEFAULT_CONTEXT_LENGTH` |
| Private symbols | leading `_` | `_validate_payload()` |
| Protocols | descriptive `PascalCase` | `ModelRuntimeProtocol` |
| Type aliases | descriptive `PascalCase` | `JobState` |

### 2.3 TypeScript Naming

| Symbol type | Convention | Example |
|---|---|---|
| Variables | `camelCase` | `jobStatus` |
| Functions | `camelCase` | `sendMessage()` |
| Classes | `PascalCase` | `AgentEngine` |
| Types | `PascalCase` | `JobRequest` |
| Interfaces | `PascalCase` (no `I` prefix) | `ModelProfile` |
| React components | `PascalCase` | `ApprovalDialog` |
| Hooks | `useSomething` | `useAgentSession` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_CONTEXT_LENGTH` |
| Event handlers | `handleSomething` | `handleApprove` |
| Boolean variables | `is`, `has`, `can`, `should`, `was` | `isLoading`, `hasError` |

Do not prefix interfaces with `I`.

### 2.4 File Naming

**TypeScript files:** `kebab-case.ts`, `kebab-case.tsx`

```
model-selector.tsx
agent-card.tsx
use-agent-session.ts
approval-dialog.tsx
job-status.ts
```

This convention is consistent throughout the codebase. Do not mix conventions.

**Python files:** `snake_case.py`

```
model_adapter.py
checkpoint_registry.py
job_manager.py
```

**Test files:**
- Python: `test_<behavior>.py`
- TypeScript unit: `<module>.test.ts`, `<component>.test.tsx`
- End-to-end: `<workflow>.spec.ts`

---

## 3. Commit Conventions

### 3.1 Commit Subject Format

```
<type>(<scope>): <description>
```

**Allowed types:**

| Type | When |
|---|---|
| `feat` | New feature implementation |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Tests only |
| `refactor` | Code refactor without behavior change |
| `chore` | Tooling, structure, maintenance |
| `perf` | Performance improvement |
| `security` | Security fix |
| `build` | Build system change |
| `ci` | CI pipeline change |

**Scope** is the subsystem or module affected: `desktop`, `backend`, `checkpoint`, `tool`, `memory`, etc.

**Description** is imperative, lowercase, no period: `add model profile validation`

### 3.2 Commit Rules

- One logical purpose per commit
- No unrelated formatting changes mixed with logic changes
- No secret values in commit messages
- No generated private artifacts
- Tests pass before commit
- Completion report submitted after commit for implementation steps

### 3.3 Forbidden Commit Messages

```
fix stuff
updates
final version
working now
wip
temp
asdf
```

---

## 4. Branch Naming

```
phase-<phase>/step-<step>-<short-description>
```

Examples:
```
phase-3/step-13-desktop-foundation
phase-4/step-19-python-backend
phase-6/step-33-agent-engine
```

---

## 5. Implementation Step Rules

Every implementation step must:
1. Read project instructions first
2. Inspect the existing repository before editing
3. Run baseline regression tests
4. Present a scope-limited plan
5. Modify only files within the approved scope
6. Preserve all architecture and security boundaries
7. Add tests for new behavior
8. Run regression tests after changes
9. Inspect the diff before staging
10. Report every changed file
11. Report assumptions and limitations
12. Provide rollback instructions
13. Submit a completion report
14. Stop at the current step boundary

---

## 6. What These Standards Do Not Cover

The following are addressed in separate documents:

| Topic | Document |
|---|---|
| Python-specific rules | `PYTHON_ENGINEERING_STANDARDS.md` |
| TypeScript, React, Electron | `TYPESCRIPT_REACT_ELECTRON_STANDARDS.md` |
| Architecture layering | `ARCHITECTURE_CONVENTIONS.md` |
| API and IPC | `API_IPC_AND_CONTRACT_STANDARDS.md` |
| Error handling and logging | `ERROR_LOGGING_AND_OBSERVABILITY_STANDARDS.md` |
| Security and privacy | `SECURITY_AND_PRIVACY_CODING_STANDARDS.md` |
| Database | `DATABASE_AND_MIGRATION_STANDARDS.md` |
| Models, agents, tools | `MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md` |
| UI/UX | `UI_UX_IMPLEMENTATION_STANDARDS.md` |
| Testing | `TESTING_AND_QUALITY_STANDARDS.md` |
| Dependencies | `DEPENDENCY_AND_PACKAGE_STANDARDS.md` |
| Documentation | `DOCUMENTATION_AND_CHANGE_MANAGEMENT.md` |
| Code review | `CODE_REVIEW_AND_COMPLETION_REPORT_STANDARD.md` |
