# AI Agent Governance Documentation

> **Directory type:** AI-agent governance, protocols, templates, and manifests
> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md) — the universal root instruction file
> **Status:** Phase 2 Step 9 — Complete
> **Next Step:** Phase 2, Step 10: Configuration and Environment Management

---

## 1. Purpose

This directory contains the detailed operating manuals, role protocols, reusable templates,
collaboration rules, and machine-readable manifest that govern all AI-assisted development
work on the Sovereign AI Studio repository.

The root file `AGENTS.md` at the repository root is the universal authority.
Documents in this directory provide the detailed procedures that support it.

---

## 2. Root Instruction Files

| File | Purpose | Authority |
|---|---|---|
| [`AGENTS.md`](../../../../AGENTS.md) | Universal root instructions — all agents | **Primary authority** |
| [`CLAUDE.md`](../../../../CLAUDE.md) | Claude-based agent entry point | Subordinate to AGENTS.md |
| [`CODEX.md`](../../../../CODEX.md) | Codex-based agent entry point | Subordinate to AGENTS.md |
| [`GEMINI.md`](../../../../GEMINI.md) | Gemini-based agent entry point | Subordinate to AGENTS.md |

---

## 3. Authoritative Documents in This Directory

### Operating Manual

| Document | Purpose |
|---|---|
| [`AI_AGENT_OPERATING_MANUAL.md`](AI_AGENT_OPERATING_MANUAL.md) | Full operating procedures for all agents |

### Role Protocols

| Document | Role |
|---|---|
| [`IMPLEMENTER_AGENT_PROTOCOL.md`](IMPLEMENTER_AGENT_PROTOCOL.md) | Primary implementation agents |
| [`INDEPENDENT_REVIEWER_PROTOCOL.md`](INDEPENDENT_REVIEWER_PROTOCOL.md) | Independent code reviewers |
| [`UI_UX_REVIEW_AGENT_PROTOCOL.md`](UI_UX_REVIEW_AGENT_PROTOCOL.md) | UI/UX review agents |
| [`SECURITY_REVIEW_AGENT_PROTOCOL.md`](SECURITY_REVIEW_AGENT_PROTOCOL.md) | Security review agents |
| [`TEST_AND_VALIDATION_AGENT_PROTOCOL.md`](TEST_AND_VALIDATION_AGENT_PROTOCOL.md) | Testing and validation agents |
| [`DOCUMENTATION_AGENT_PROTOCOL.md`](DOCUMENTATION_AGENT_PROTOCOL.md) | Documentation agents |
| [`MIGRATION_AGENT_PROTOCOL.md`](MIGRATION_AGENT_PROTOCOL.md) | Migration agents |
| [`RELEASE_AGENT_PROTOCOL.md`](RELEASE_AGENT_PROTOCOL.md) | Release agents |

### Collaboration and Scope

| Document | Purpose |
|---|---|
| [`MULTI_AGENT_COLLABORATION_RULES.md`](MULTI_AGENT_COLLABORATION_RULES.md) | Role separation and branch isolation |
| [`SCOPE_AND_STOP_CONDITIONS.md`](SCOPE_AND_STOP_CONDITIONS.md) | Mandatory stop conditions |

### Templates

| Document | Purpose |
|---|---|
| [`STEP_EXECUTION_TEMPLATE.md`](STEP_EXECUTION_TEMPLATE.md) | Reusable step execution planning template |
| [`COMPLETION_REPORT_TEMPLATE.md`](COMPLETION_REPORT_TEMPLATE.md) | Reusable completion report template |
| [`REVIEW_REPORT_TEMPLATE.md`](REVIEW_REPORT_TEMPLATE.md) | Reusable review report template |

### Manifest

| Document | Purpose |
|---|---|
| [`AI_AGENT_INSTRUCTIONS_MANIFEST.json`](AI_AGENT_INSTRUCTIONS_MANIFEST.json) | Machine-readable instruction system manifest |

---

## 4. Instruction Precedence (Summary)

1. Safety, security, privacy, and legal restrictions
2. Explicit project-owner instructions
3. Approved phase-and-step prompt
4. `AGENTS.md` (root authority)
5. Directory-specific `AGENTS.md` (when introduced in later phases — may only strengthen rules)
6. Approved architecture and engineering documents
7. Provider compatibility files
8. Existing code patterns
9. Agent assumptions

---

## 5. Key Rules

- Every agent must read `AGENTS.md` before any repository work.
- Agents must inspect before editing.
- Agents must run baseline tests before making changes.
- Agents must produce a completion report.
- Multiple agents must not edit the same branch simultaneously.
- Reviewers begin in read-only mode.
- No remote push without explicit project-owner approval.
- No next-step work without explicit project-owner approval.
- ForgeMind Studio is protected and must not be moved, copied, or broken.

---

## 6. Next Planned Step

**Phase 2, Step 10: Configuration and Environment Management**

Step 10 will establish the development environment configuration, workspace tooling,
and dependency management foundations required before source implementation begins.

Phase 2 Step 9 is complete. Phase 2 Step 10 has not been started.
