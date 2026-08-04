# Sovereign AI Studio Engineering Documentation

> **Directory type:** Engineering foundation and repository governance
> **Status:** Phase 2 Step 12 — Bootstrap complete; Phase 2 engineering foundation complete
> **Current Step:** Phase 2, Step 12: Local Development Bootstrap and Baseline Tests
> **Next Step:** Phase 3, Step 13: Electron, React, and TypeScript Desktop Foundation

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
| AI agent instruction system | Complete (Phase 2 Step 9) |
| Configuration and environment contracts | Complete (Phase 2 Step 10) |
| Dependency strategy defined | Complete (Phase 2 Step 11) |
| Local bootstrap and baseline tests | Complete (Phase 2 Step 12) |
| **Phase 2** | **Complete** |
| Workspace manager configured | Complete (Phase 2 Step 12) |
| Package manager configured | Not started |
| TypeScript build tooling | Not started |
| Python backend project | Not started |
| Desktop application | Not started |
| AI agent instruction files | Complete (Phase 2 Step 9) |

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

## 4.2 AI Agent Governance (Phase 2 Step 9)

| Document | Contents |
|---|---|
| [`AGENTS.md`](../../../AGENTS.md) | **Universal root AI-agent instructions** — all agents read this first |
| [`CLAUDE.md`](../../../CLAUDE.md) | Concise entry point for Claude-based coding agents |
| [`CODEX.md`](../../../CODEX.md) | Concise entry point for Codex-based coding agents |
| [`GEMINI.md`](../../../GEMINI.md) | Concise entry point for Gemini-based coding agents |
| [`ai-agents/AI_AGENT_OPERATING_MANUAL.md`](ai-agents/AI_AGENT_OPERATING_MANUAL.md) | Full operating manual for all AI coding agents |
| [`ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md`](ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md) | Primary implementer agent responsibilities |
| [`ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md`](ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md) | Independent reviewer — read-only start, findings first |
| [`ai-agents/UI_UX_REVIEW_AGENT_PROTOCOL.md`](ai-agents/UI_UX_REVIEW_AGENT_PROTOCOL.md) | Visual, accessibility, and interaction review |
| [`ai-agents/SECURITY_REVIEW_AGENT_PROTOCOL.md`](ai-agents/SECURITY_REVIEW_AGENT_PROTOCOL.md) | Security and privacy audit protocol |
| [`ai-agents/TEST_AND_VALIDATION_AGENT_PROTOCOL.md`](ai-agents/TEST_AND_VALIDATION_AGENT_PROTOCOL.md) | Test planning, execution, and recording |
| [`ai-agents/DOCUMENTATION_AGENT_PROTOCOL.md`](ai-agents/DOCUMENTATION_AGENT_PROTOCOL.md) | Accurate documentation requirements |
| [`ai-agents/MIGRATION_AGENT_PROTOCOL.md`](ai-agents/MIGRATION_AGENT_PROTOCOL.md) | ForgeMind-to-Sovereign migration protocol |
| [`ai-agents/RELEASE_AGENT_PROTOCOL.md`](ai-agents/RELEASE_AGENT_PROTOCOL.md) | Release readiness verification |
| [`ai-agents/MULTI_AGENT_COLLABORATION_RULES.md`](ai-agents/MULTI_AGENT_COLLABORATION_RULES.md) | Branch isolation and role separation |
| [`ai-agents/SCOPE_AND_STOP_CONDITIONS.md`](ai-agents/SCOPE_AND_STOP_CONDITIONS.md) | Mandatory stop conditions |
| [`ai-agents/STEP_EXECUTION_TEMPLATE.md`](ai-agents/STEP_EXECUTION_TEMPLATE.md) | Step planning template |
| [`ai-agents/COMPLETION_REPORT_TEMPLATE.md`](ai-agents/COMPLETION_REPORT_TEMPLATE.md) | Step completion report template |
| [`ai-agents/REVIEW_REPORT_TEMPLATE.md`](ai-agents/REVIEW_REPORT_TEMPLATE.md) | Review report template |
| [`ai-agents/AI_AGENT_INSTRUCTIONS_MANIFEST.json`](ai-agents/AI_AGENT_INSTRUCTIONS_MANIFEST.json) | Machine-readable instruction system manifest |

1. ForgeMind Studio remains at the repository root — do not move it
2. No code is added to reserved directories until their owner phase begins
3. `legacy/forgemind/` is reserved but contains no copied ForgeMind source
4. Every directory has a README explaining its purpose and status
5. No workspace manager, package manager, or build tooling is added until Phase 2 Step 9+
6. No new code imports legacy ForgeMind internals without an approved adapter

---

## 4.5 Bootstrap and Baseline Tests (Phase 2 Step 12)

| Document | Contents |
|---|---|
| [`bootstrap/README.md`](bootstrap/README.md) | Bootstrap documentation index |
| [`bootstrap/LOCAL_DEVELOPMENT_BOOTSTRAP.md`](bootstrap/LOCAL_DEVELOPMENT_BOOTSTRAP.md) | Developer setup guide |
| [`bootstrap/TOOLCHAIN_VERSION_MATRIX.md`](bootstrap/TOOLCHAIN_VERSION_MATRIX.md) | Exact approved tool versions |
| [`bootstrap/BASELINE_TEST_STRATEGY.md`](bootstrap/BASELINE_TEST_STRATEGY.md) | Test group separation and regression rules |
| [`bootstrap/CLEAN_ENVIRONMENT_REPRODUCTION.md`](bootstrap/CLEAN_ENVIRONMENT_REPRODUCTION.md) | Reproduction procedure |
| [`bootstrap/BOOTSTRAP_TROUBLESHOOTING.md`](bootstrap/BOOTSTRAP_TROUBLESHOOTING.md) | Common failure states |
| [`bootstrap/BASELINE_TEST_RESULTS_TEMPLATE.md`](bootstrap/BASELINE_TEST_RESULTS_TEMPLATE.md) | Test result recording template |
| [`bootstrap/BOOTSTRAP_MANIFEST.json`](bootstrap/BOOTSTRAP_MANIFEST.json) | Machine-readable bootstrap manifest |

| Document | Contents |
|---|---|
| [`dependencies/README.md`](dependencies/README.md) | Dependency governance directory index |
| [`dependencies/DEPENDENCY_AND_VERSION_MANAGEMENT_STRATEGY.md`](dependencies/DEPENDENCY_AND_VERSION_MANAGEMENT_STRATEGY.md) | Full strategy document |
| [`dependencies/NODE_AND_DESKTOP_DEPENDENCY_POLICY.md`](dependencies/NODE_AND_DESKTOP_DEPENDENCY_POLICY.md) | pnpm, version ranges, workspace protocol, renderer security |
| [`dependencies/PYTHON_AND_AI_DEPENDENCY_POLICY.md`](dependencies/PYTHON_AND_AI_DEPENDENCY_POLICY.md) | uv, PEP 621, AI runtime isolation, provider SDKs |
| [`dependencies/TOOLCHAIN_VERSION_POLICY.md`](dependencies/TOOLCHAIN_VERSION_POLICY.md) | Node LTS, Python, pnpm, uv version policy |
| [`dependencies/LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md`](dependencies/LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md) | Lockfile rules, reproducibility levels, offline planning |
| [`dependencies/DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md`](dependencies/DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md) | Security review, license policy, provenance, supply chain |
| [`dependencies/OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md`](dependencies/OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md) | GPU, platform-specific, and optional runtime dependencies |
| [`dependencies/DEPENDENCY_CHANGE_WORKFLOW.md`](dependencies/DEPENDENCY_CHANGE_WORKFLOW.md) | Step-by-step dependency change process |
| [`dependencies/DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md`](dependencies/DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md) | Reusable change proposal template |
| [`dependencies/FORGEMIND_DEPENDENCY_BASELINE.json`](dependencies/FORGEMIND_DEPENDENCY_BASELINE.json) | Recorded ForgeMind dependency baseline |
| [`dependencies/DEPENDENCY_INVENTORY_TEMPLATE.json`](dependencies/DEPENDENCY_INVENTORY_TEMPLATE.json) | Template for future dependency inventories |
| [`dependencies/DEPENDENCY_MANAGEMENT_MANIFEST.json`](dependencies/DEPENDENCY_MANAGEMENT_MANIFEST.json) | Machine-readable strategy manifest |

| Document | Contents |
|---|---|
| [`config/README.md`](../../../config/README.md) | Configuration directory index |
| [`config/environment-variables.json`](../../../config/environment-variables.json) | Authoritative environment-variable catalog |
| [`config/local.example.json`](../../../config/local.example.json) | Safe local override example |
| [`config/profiles/development.json`](../../../config/profiles/development.json) | Development environment profile |
| [`config/profiles/test.json`](../../../config/profiles/test.json) | Test environment profile |
| [`config/profiles/production.json`](../../../config/profiles/production.json) | Production environment profile |
| [`config/schemas/runtime-config.schema.json`](../../../config/schemas/runtime-config.schema.json) | JSON schema for tracked profiles |
| [`config/schemas/environment-variable-catalog.schema.json`](../../../config/schemas/environment-variable-catalog.schema.json) | JSON schema for variable catalog |
| [`CONFIGURATION_AND_ENVIRONMENT_MANAGEMENT.md`](CONFIGURATION_AND_ENVIRONMENT_MANAGEMENT.md) | Full configuration strategy |
| [`CONFIGURATION_PRECEDENCE_AND_OVERRIDES.md`](CONFIGURATION_PRECEDENCE_AND_OVERRIDES.md) | Precedence rules and security invariants |
| [`SECRETS_AND_CREDENTIALS_POLICY.md`](SECRETS_AND_CREDENTIALS_POLICY.md) | Secrets classification and storage policy |
| [`CONFIGURATION_VALIDATION_AND_ERROR_POLICY.md`](CONFIGURATION_VALIDATION_AND_ERROR_POLICY.md) | Validation rules and error contracts |
| [`CONFIGURATION_MANIFEST.json`](CONFIGURATION_MANIFEST.json) | Machine-readable configuration manifest |

---

## 5. Next Planned Step

**Phase 3, Step 13: Electron, React, and TypeScript Desktop Foundation**

Step 13 will create the Electron main process, React renderer, TypeScript foundation, and Vite build configuration for the Sovereign AI Studio desktop application.

Phase 2 is complete. Phase 3 Step 13 has not been started.
