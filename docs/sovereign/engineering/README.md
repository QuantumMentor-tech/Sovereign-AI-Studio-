# Sovereign AI Studio Engineering Documentation

> **Directory type:** Engineering foundation and repository governance
> **Status:** Phase 2 Step 8 — Coding standards and architecture conventions defined
> **Current Step:** Phase 2, Step 8: Coding Standards and Architecture Conventions
> **Next Step:** Phase 2, Step 9: AI Agent Instruction Files

---

## 1. Purpose

This directory contains authoritative engineering documentation for the Sovereign AI Studio
repository structure, package boundaries, directory ownership, dependency rules, and the
ForgeMind legacy root transition policy.

These documents govern all Phase 2 and later implementation work.

---

## 2. Current Engineering Status

| Milestone | Status |
|---|---|
| Monorepo directory skeleton | Complete (Phase 2 Step 7) |
| Coding standards | Complete (Phase 2 Step 8) |
| Workspace manager configured | Not started |
| Package manager configured | Not started |
| TypeScript build tooling | Not started |
| Python backend project | Not started |
| Desktop application | Not started |
| AI agent instruction files | Not started (Phase 2 Step 9) |

---

## 3. Authoritative Documents

| Document | Contents |
|---|---|
| [`MONOREPO_STRUCTURE.md`](MONOREPO_STRUCTURE.md) | Full repository structure, active vs. reserved, validation |
| [`PACKAGE_AND_SERVICE_BOUNDARIES.md`](PACKAGE_AND_SERVICE_BOUNDARIES.md) | Each package and service boundary definition |
| [`DIRECTORY_OWNERSHIP.md`](DIRECTORY_OWNERSHIP.md) | Owner, phase, security classification, allowed content |
| [`DEPENDENCY_DIRECTION_RULES.md`](DEPENDENCY_DIRECTION_RULES.md) | Import rules, forbidden imports, Mermaid diagram |
| [`LEGACY_ROOT_TRANSITION_POLICY.md`](LEGACY_ROOT_TRANSITION_POLICY.md) | ForgeMind root state and future migration requirements |
| [`MONOREPO_MANIFEST.json`](MONOREPO_MANIFEST.json) | Machine-readable structure manifest |

---

## 4.1 Engineering Standards (Phase 2 Step 8)

| Document | Contents |
|---|---|
| [`CODING_STANDARDS.md`](CODING_STANDARDS.md) | Universal principles, naming, commits, Git, agent behavior |
| [`ARCHITECTURE_CONVENTIONS.md`](ARCHITECTURE_CONVENTIONS.md) | Layering, dependency direction, service rules |
| [`PYTHON_ENGINEERING_STANDARDS.md`](PYTHON_ENGINEERING_STANDARDS.md) | Type hints, exceptions, async, file ops, PyTorch, docs |
| [`TYPESCRIPT_REACT_ELECTRON_STANDARDS.md`](TYPESCRIPT_REACT_ELECTRON_STANDARDS.md) | Strict TS, React components, hooks, Electron process rules |
| [`API_IPC_AND_CONTRACT_STANDARDS.md`](API_IPC_AND_CONTRACT_STANDARDS.md) | Contract fields, error results, versioning, IPC rules |
| [`ERROR_LOGGING_AND_OBSERVABILITY_STANDARDS.md`](ERROR_LOGGING_AND_OBSERVABILITY_STANDARDS.md) | Error categories, structured logging, observability |
| [`SECURITY_AND_PRIVACY_CODING_STANDARDS.md`](SECURITY_AND_PRIVACY_CODING_STANDARDS.md) | Least privilege, validation, secrets, privacy, local-only |
| [`TESTING_AND_QUALITY_STANDARDS.md`](TESTING_AND_QUALITY_STANDARDS.md) | Test levels, regression rule, coverage expectations |
| [`UI_UX_IMPLEMENTATION_STANDARDS.md`](UI_UX_IMPLEMENTATION_STANDARDS.md) | Design system, interaction states, accessibility, regressions |
| [`DATABASE_AND_MIGRATION_STANDARDS.md`](DATABASE_AND_MIGRATION_STANDARDS.md) | Schema versions, migrations, SQL, backup |
| [`MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md`](MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md) | Adapter protocols, agent manifests, tool permissions |
| [`DEPENDENCY_AND_PACKAGE_STANDARDS.md`](DEPENDENCY_AND_PACKAGE_STANDARDS.md) | Dependency approval, license, security, circular deps |
| [`DOCUMENTATION_AND_CHANGE_MANAGEMENT.md`](DOCUMENTATION_AND_CHANGE_MANAGEMENT.md) | Docstrings, TODOs, breaking changes, changelog, ADRs |
| [`CODE_REVIEW_AND_COMPLETION_REPORT_STANDARD.md`](CODE_REVIEW_AND_COMPLETION_REPORT_STANDARD.md) | Completion report template, reviewer checklist, AI agent rules |
| [`ENGINEERING_STANDARDS_MANIFEST.json`](ENGINEERING_STANDARDS_MANIFEST.json) | Machine-readable standards manifest |

---

## 4. Key Engineering Rules

1. ForgeMind Studio remains at the repository root — do not move it
2. No code is added to reserved directories until their owner phase begins
3. `legacy/forgemind/` is reserved but contains no copied ForgeMind source
4. Every directory has a README explaining its purpose and status
5. No workspace manager, package manager, or build tooling is added until Phase 2 Step 9+
6. No new code imports legacy ForgeMind internals without an approved adapter

---

## 5. Next Planned Step

**Phase 2, Step 9: AI Agent Instruction Files**

Step 9 will define the declarative agent instruction files and system prompt templates
that govern specialist agent behavior, domain scope, permission boundaries, and
evaluation criteria for the Sovereign AI Studio agents.

Phase 2 Step 8 is complete. Phase 2 Step 9 has not been started.
