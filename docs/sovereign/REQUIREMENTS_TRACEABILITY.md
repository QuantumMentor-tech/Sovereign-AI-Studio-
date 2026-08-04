# Sovereign AI Studio Requirements Traceability

> **Document type:** Requirements traceability register
> **Status:** Confirmed for Phase 1 Step 4
> **Format:** SOV-\<CATEGORY\>-\<NUMBER\>

Categories: PRD Product | USR User | LOC Local operation | MDL Model | AGT Agent |
TLS Tools | MEM Memory | SEC Security | PRV Privacy | UIX UI/UX | LAB Model Lab |
TST Testing | OPS Operations | REL Release | DOC Documentation | ACC Accessibility |
CMP Compatibility

---

## Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-PRD-001 | The platform must be a cross-platform desktop application targeting Windows, macOS, and Linux | P0 | Alpha | 2 | 10 | Build verification on all platforms | Planned | Low |
| SOV-PRD-002 | The platform must provide a local-first operating mode as the default | P0 | Alpha | 2 | 10 | Architecture review + runtime verification | Planned | Low |
| SOV-PRD-003 | The platform must operate without requiring a mandatory cloud account | P0 | Alpha | 2 | 10 | Integration test — no-account startup | Planned | Low |
| SOV-PRD-004 | The existing ForgeMind Studio Python CLI must remain functional | P0 | Alpha | 1 | 6 | ForgeMind test suite pass | Existing | Low |
| SOV-PRD-005 | The platform must provide a unified workspace for professional AI-assisted tasks | P0 | MVP | 3 | 15 | Workflow completion tests | Planned | Low |
| SOV-PRD-006 | The platform must support projects and workspaces with persistent context | P0 | Alpha | 2 | 10 | Project lifecycle tests | Planned | Low |
| SOV-PRD-007 | The platform must produce an installable package for each supported platform | P0 | v1.0 | 18 | 110 | Installer tests per platform | Planned | Medium |
| SOV-PRD-008 | The platform must provide onboarding for new users | P0 | v1.0 | 18 | 110 | User onboarding test | Planned | Low |
| SOV-PRD-009 | Scope changes to P0 requirements require written impact review and project-owner approval | P0 | All | 1 | 4 | Decision ledger review | Planned | Low |
| SOV-USR-001 | The platform must support seven defined user persona groups | P0 | MVP | 3 | 15 | Persona workflow tests | Planned | Low |
| SOV-USR-002 | Users must be able to stop or cancel any in-progress operation | P0 | Alpha | 2 | 10 | Cancellation tests | Planned | High |
| SOV-USR-003 | Users must be able to review tool permissions for each agent | P0 | Alpha | 2 | 11 | Permission review UI tests | Planned | Medium |
| SOV-USR-004 | Users must be able to view task history | P0 | Alpha | 2 | 10 | Task history retrieval tests | Planned | Low |
| SOV-USR-005 | Users must be able to recover from failed agent file changes | P0 | MVP | 4 | 22 | File recovery tests | Planned | High |
| SOV-USR-006 | Users must see which agent and model handled each task | P0 | Alpha | 2 | 10 | Agent/model attribution UI tests | Planned | Low |
| SOV-LOC-001 | Local-only mode must disable all external network requests | P0 | Alpha | 2 | 10 | Network traffic audit | Planned | Critical |
| SOV-LOC-002 | Core features must function without network access in local-only mode | P0 | Alpha | 2 | 10 | Offline functional test | Planned | High |
| SOV-LOC-003 | Local-only mode must be testable independently of connected mode | P0 | Alpha | 2 | 10 | Isolated environment test | Planned | Medium |
| SOV-LOC-004 | External provider use must be explicitly opt-in and user-configured | P0 | Alpha | 2 | 10 | Provider config flow test | Planned | High |
| SOV-LOC-005 | The platform must function on CPU-only hardware | P0 | Alpha | 2 | 10 | CPU-only launch and inference test | Planned | Medium |
| SOV-MDL-001 | The platform must support a model registry for discovering and managing local models | P0 | Alpha | 2 | 10 | Model registry CRUD tests | Planned | Low |
| SOV-MDL-002 | At least one compatible local model format must be loadable at alpha | P0 | Alpha | 2 | 10 | Model load integration test | Planned | Medium |
| SOV-MDL-003 | Models must be loadable and unloadable without restarting the platform | P0 | Alpha | 2 | 10 | Model load/unload cycle tests | Planned | Low |
| SOV-MDL-004 | Streaming generation must be functional with the local model runtime | P0 | Alpha | 2 | 10 | Streaming generation tests | Planned | Low |
| SOV-MDL-005 | Generation must be cancellable and leave no corrupted state | P0 | Alpha | 2 | 10 | Generation cancellation tests | Planned | High |
| SOV-MDL-006 | Context limits must be enforced during generation | P0 | Alpha | 2 | 10 | Context limit enforcement tests | Planned | Medium |
| SOV-MDL-007 | Hardware detection must report CPU, GPU, and available memory | P0 | Alpha | 2 | 10 | Hardware detection test | Planned | Low |
| SOV-MDL-008 | External LLM providers must be optional — no core feature may require one | P0 | Alpha | 2 | 10 | Core feature tests with no provider configured | Planned | High |
| SOV-MDL-009 | Provider API keys must be stored encrypted at rest | P0 | Alpha | 2 | 10 | Key storage encryption verification | Planned | Critical |
| SOV-MDL-010 | Provider usage controls must be user-configurable | P0 | Alpha | 2 | 10 | Usage control UI tests | Planned | Medium |
| SOV-AGT-001 | An agent registry must track all available agents and their capabilities | P0 | Alpha | 2 | 11 | Agent registry tests | Planned | Low |
| SOV-AGT-002 | Sovereign Assistant must be operational at MVP | P0 | MVP | 4 | 22 | Sovereign Assistant workflow tests | Planned | Low |
| SOV-AGT-003 | Sovereign Coder must be operational at MVP | P0 | MVP | 4 | 25 | Sovereign Coder workflow tests | Planned | High |
| SOV-AGT-004 | Sovereign Writer must be operational at MVP | P0 | MVP | 4 | 26 | Sovereign Writer workflow tests | Planned | Low |
| SOV-AGT-005 | Sovereign Business must be operational at MVP | P0 | MVP | 4 | 27 | Sovereign Business workflow tests | Planned | Medium |
| SOV-AGT-006 | Sovereign Research must be operational at MVP | P0 | MVP | 4 | 28 | Sovereign Research workflow tests | Planned | Medium |
| SOV-AGT-007 | Sovereign Market must be operational at MVP | P0 | MVP | 4 | 29 | Sovereign Market workflow tests | Planned | Low |
| SOV-AGT-008 | Each MVP agent must pass its provisional benchmark minimum before MVP declaration | P0 | MVP | 4 | 30 | Agent benchmark suite | Planned | High |
| SOV-AGT-009 | Agents must not execute destructive actions without explicit user approval | P0 | Alpha | 2 | 11 | Destructive action approval tests | Planned | Critical |
| SOV-AGT-010 | Agents must not expand their own tool permissions | P0 | Alpha | 2 | 11 | Permission escalation tests | Planned | Critical |
| SOV-AGT-011 | Agents must produce honest uncertainty or escalation on unsupported tasks | P0 | MVP | 4 | 22 | Out-of-scope task test suite | Planned | High |
| SOV-AGT-012 | Individual agents must be disableable without affecting other agents | P0 | MVP | 4 | 22 | Agent isolation tests | Planned | Medium |
| SOV-TLS-001 | A tool registry must track all tools and their permission scopes | P0 | Alpha | 2 | 11 | Tool registry tests | Planned | Low |
| SOV-TLS-002 | Read-only and write tool permissions must be enforced distinctly | P0 | Alpha | 2 | 11 | Permission enforcement tests | Planned | Critical |
| SOV-TLS-003 | File-tool access must be restricted to declared workspaces | P0 | Alpha | 2 | 11 | File scope enforcement tests | Planned | Critical |
| SOV-TLS-004 | Terminal execution must be sandboxed to declared scope | P0 | Alpha | 2 | 11 | Terminal sandbox tests | Planned | Critical |
| SOV-TLS-005 | Git operations must require user approval before commit or push | P0 | MVP | 4 | 25 | Git approval workflow tests | Planned | High |
| SOV-TLS-006 | Tool execution timeouts must be enforced | P0 | Alpha | 2 | 11 | Timeout enforcement tests | Planned | Medium |
| SOV-TLS-007 | Tool cancellation must leave no corrupted project state | P0 | Alpha | 2 | 11 | Tool cancellation state tests | Planned | High |
| SOV-TLS-008 | Audit events must be written for every tool use | P0 | Alpha | 2 | 11 | Audit log completeness tests | Planned | High |
| SOV-TLS-009 | Destructive file actions must display a preview before execution | P0 | Alpha | 2 | 11 | Destructive action preview UI test | Planned | High |
| SOV-TLS-010 | Rollback must be available for all file-change workflows in Sovereign Coder | P0 | MVP | 4 | 25 | Rollback integration tests | Planned | High |
| SOV-MEM-001 | Conversation memory must be retained within a session | P0 | Alpha | 2 | 10 | Session memory test | Planned | Low |
| SOV-MEM-002 | Long-term memory must require explicit user action to persist | P0 | Alpha | 2 | 10 | Memory persistence opt-in test | Planned | High |
| SOV-MEM-003 | Project memory must be scoped per workspace | P0 | Alpha | 2 | 10 | Project memory isolation test | Planned | Medium |
| SOV-MEM-004 | Memory deletion must be immediate and verifiably complete | P0 | Alpha | 2 | 10 | Memory deletion verification test | Planned | Critical |
| SOV-MEM-005 | Users must be able to export stored memory | P0 | Alpha | 2 | 10 | Memory export test | Planned | Medium |
| SOV-MEM-006 | Stored memory must be encrypted at rest where required | P0 | Alpha | 2 | 10 | Memory encryption verification | Planned | High |
| SOV-MEM-007 | Local documents must be ingestable for retrieval | P0 | Alpha | 2 | 12 | Document ingestion tests | Planned | Low |
| SOV-MEM-008 | Retrieval must return relevant results from ingested documents | P0 | MVP | 3 | 15 | RAG retrieval quality tests | Planned | Medium |
| SOV-SEC-001 | No unresolved critical security findings at beta | P0 | Beta | 16 | 101 | Security review sign-off | Planned | Critical |
| SOV-SEC-002 | No high-severity findings without approved written mitigation at beta | P0 | Beta | 16 | 101 | Security review exception register | Planned | High |
| SOV-SEC-003 | Destructive tool actions must require explicit approval before execution | P0 | Alpha | 2 | 11 | Destructive action approval tests | Planned | Critical |
| SOV-SEC-004 | Emergency stop must halt all active agent activity | P0 | MVP | 4 | 22 | Emergency stop tests on all platforms | Planned | Critical |
| SOV-SEC-005 | Prompt-injection test suite must exist and pass at beta | P0 | Beta | 16 | 102 | Prompt injection test results | Planned | High |
| SOV-SEC-006 | Data-exfiltration test suite must exist and pass at beta | P0 | Beta | 16 | 102 | Data exfiltration test results | Planned | Critical |
| SOV-SEC-007 | Model quarantine must prevent loading of quarantined models | P0 | Advanced | 13 | 80 | Model quarantine tests | Planned | Medium |
| SOV-SEC-008 | No hardcoded secrets, keys, or credentials in source code | P0 | All | 1 | 4 | Automated secret scanning | Planned | Critical |
| SOV-SEC-009 | Threat model must be documented and reviewed at beta | P0 | Beta | 16 | 101 | Threat model document + review | Planned | High |
| SOV-PRV-001 | Local-only mode must produce zero unapproved external network requests | P0 | Alpha | 2 | 10 | Network traffic audit | Planned | Critical |
| SOV-PRV-002 | Every external data transfer must be visible before execution | P0 | Alpha | 2 | 10 | External transfer visibility tests | Planned | Critical |
| SOV-PRV-003 | User data must not enter any training pipeline by default | P0 | MVP | 4 | 22 | Data flow audit | Planned | Critical |
| SOV-PRV-004 | API keys and credentials must never appear in normal logs | P0 | Alpha | 2 | 10 | Log inspection tests | Planned | Critical |
| SOV-PRV-005 | Provider credentials must be encrypted at rest | P0 | Alpha | 2 | 10 | Encryption verification test | Planned | Critical |
| SOV-PRV-006 | No silent telemetry in any configuration | P0 | Beta | 16 | 102 | Network traffic audit with telemetry disabled | Planned | Critical |
| SOV-PRV-007 | Privacy disclosure must be present for all external-transfer scenarios | P0 | MVP | 4 | 22 | UI privacy disclosure review | Planned | High |
| SOV-PRV-008 | Audit logs must not be transmitted to external services without user action | P0 | Beta | 16 | 102 | Log data flow audit | Planned | High |
| SOV-UIX-001 | No hidden primary navigation at minimum supported window size | P0 | Beta | 17 | 104 | Visual regression at minimum size | Planned | Medium |
| SOV-UIX-002 | No clipped critical controls at minimum supported window size | P0 | Beta | 17 | 104 | Visual regression at minimum size | Planned | Medium |
| SOV-UIX-003 | All primary workflows must be keyboard accessible | P0 | Beta | 17 | 104 | Keyboard navigation audit | Planned | High |
| SOV-UIX-004 | Focus states must be visible on all interactive controls | P0 | Beta | 17 | 104 | Accessibility audit | Planned | High |
| SOV-UIX-005 | Loading, empty, error, disabled, and permission states must exist for primary components | P0 | MVP | 4 | 22 | UI state coverage audit | Planned | Medium |
| SOV-UIX-006 | Core UI must follow WCAG 2.2 AA where applicable | P0 | Beta | 17 | 104 | Accessibility audit with assistive tech | Planned | High |
| SOV-UIX-007 | Visual-regression baselines must exist for all major pages | P0 | Beta | 17 | 104 | Visual regression setup verification | Planned | Medium |
| SOV-UIX-008 | Dark design system must be implemented and consistent | P0 | Alpha | 2 | 10 | Design system audit | Planned | Low |
| SOV-LAB-001 | All existing ForgeMind compatibility tests must continue to pass | P0 | All | 1 | 6 | ForgeMind test suite | Existing | High |
| SOV-LAB-002 | Tokenizer format compatibility must be preserved or explicitly migrated | P0 | Pre-migration | 1 | 6 | Tokenizer compatibility tests | Planned | Critical |
| SOV-LAB-003 | Shard format compatibility must be preserved or explicitly migrated | P0 | Pre-migration | 1 | 6 | Shard compatibility tests | Planned | Critical |
| SOV-LAB-004 | Checkpoint format compatibility must be preserved or explicitly migrated | P0 | Pre-migration | 1 | 6 | Checkpoint compatibility tests | Planned | Critical |
| SOV-LAB-005 | Training jobs must report progress in the Model Lab desktop interface | P0 | Advanced | 15 | 93 | Model Lab integration tests | Planned | Medium |
| SOV-LAB-006 | Training cancellation must not corrupt approved artifacts | P0 | Advanced | 15 | 93 | Training cancellation tests | Planned | High |
| SOV-LAB-007 | Failed training must not corrupt the checkpoint store | P0 | Advanced | 15 | 93 | Training failure isolation tests | Planned | High |
| SOV-LAB-008 | Model Lab diagnostics must be accessible from the desktop interface | P0 | Advanced | 15 | 93 | Diagnostic UI tests | Planned | Medium |
| SOV-TST-001 | Unit tests must cover critical security and permission paths | P0 | Beta | 17 | 104 | Coverage report for security modules | Planned | High |
| SOV-TST-002 | Integration tests must exist for all primary workflows | P0 | MVP | 11 | 70 | Integration test suite completeness | Planned | High |
| SOV-TST-003 | End-to-end tests must cover all primary user workflows | P0 | Beta | 17 | 104 | E2E test completeness | Planned | High |
| SOV-TST-004 | Visual-regression tests must exist for all major UI pages | P0 | Beta | 17 | 104 | Visual regression test coverage | Planned | Medium |
| SOV-TST-005 | Accessibility tests must be included in the CI pipeline | P0 | Beta | 17 | 104 | Accessibility test results | Planned | High |
| SOV-TST-006 | Agent benchmark suites must exist for all six MVP specialists | P0 | MVP | 11 | 70 | Benchmark suite presence and results | Planned | High |
| SOV-TST-007 | No existing ForgeMind test may be deleted to suppress a failure | P0 | All | 1 | 4 | Test count monitoring | Planned | Critical |
| SOV-OPS-001 | Local Python backend must start and stop cleanly | P0 | Alpha | 2 | 10 | Backend lifecycle tests | Planned | Medium |
| SOV-OPS-002 | Desktop-to-backend communication must work including streaming and cancellation | P0 | Alpha | 2 | 10 | Communication integration tests | Planned | Medium |
| SOV-OPS-003 | SQLite schema migrations must be versioned and idempotent | P0 | Alpha | 2 | 10 | Migration tests | Planned | High |
| SOV-OPS-004 | Hardware detection must report available resources | P0 | Alpha | 2 | 10 | Hardware detection test | Planned | Low |
| SOV-OPS-005 | Backup and recovery guidance must be documented before v1.0 | P0 | v1.0 | 18 | 110 | Documentation review | Planned | Medium |
| SOV-REL-001 | No critical data-loss defect at any declared release stage | P0 | All | Per stage | Per stage | Release review checklist | Planned | Critical |
| SOV-REL-002 | No unapproved external data transfer in any test configuration | P0 | All | Per stage | Per stage | Privacy gate tests | Planned | Critical |
| SOV-REL-003 | Installable builds must be available for all three supported platforms at v1.0 | P0 | v1.0 | 18 | 110 | Installer verification tests | Planned | High |
| SOV-REL-004 | Uninstall must be complete including all user data on user request | P0 | v1.0 | 18 | 110 | Uninstall verification tests | Planned | High |
| SOV-REL-005 | Known limitations must be published at v1.0 | P0 | v1.0 | 18 | 110 | Documentation review | Planned | Medium |
| SOV-DOC-001 | Setup guide must be available at v1.0 | P0 | v1.0 | 18 | 110 | Documentation completeness review | Planned | Medium |
| SOV-DOC-002 | Agent permission guide must be available at MVP | P0 | MVP | 11 | 70 | Documentation review | Planned | Medium |
| SOV-DOC-003 | Local-only mode guide must be available at MVP | P0 | MVP | 11 | 70 | Documentation review | Planned | Medium |
| SOV-DOC-004 | Provider privacy guide must be available at MVP | P0 | MVP | 11 | 70 | Documentation review | Planned | Medium |
| SOV-DOC-005 | Troubleshooting guide must be available at MVP | P0 | MVP | 11 | 70 | Documentation review | Planned | Low |
| SOV-DOC-006 | Security and privacy guide must be available at v1.0 | P0 | v1.0 | 18 | 110 | Documentation review | Planned | Medium |
| SOV-DOC-007 | Upgrade guide must be available at v1.0 | P0 | v1.0 | 18 | 110 | Documentation review | Planned | Medium |
| SOV-ACC-001 | All primary workflows must be operable via keyboard | P0 | Beta | 17 | 104 | Keyboard navigation audit | Planned | High |
| SOV-ACC-002 | Core UI contrast must meet WCAG 2.2 AA requirements | P0 | Beta | 17 | 104 | Contrast audit | Planned | High |
| SOV-ACC-003 | Focus states must be visible on all interactive controls | P0 | Beta | 17 | 104 | Accessibility audit | Planned | High |
| SOV-CMP-001 | ForgeMind checkpoint schema must be preserved or migrated with explicit approval | P0 | Pre-migration | 1 | 6 | Checkpoint compatibility tests | Planned | Critical |
| SOV-CMP-002 | ForgeMind tokenizer format must be preserved or migrated with explicit approval | P0 | Pre-migration | 1 | 6 | Tokenizer compatibility tests | Planned | Critical |
| SOV-CMP-003 | ForgeMind shard format must be preserved or migrated with explicit approval | P0 | Pre-migration | 1 | 6 | Shard compatibility tests | Planned | Critical |
| SOV-CMP-004 | ForgeMind config schemas must be preserved or migrated with explicit approval | P0 | Pre-migration | 1 | 6 | Config schema compatibility tests | Planned | High |
| SOV-CMP-005 | ForgeMind CLI command names must be preserved or deprecated with migration guide | P0 | Pre-migration | 1 | 6 | CLI compatibility tests | Planned | High |
| SOV-CMP-006 | ForgeMind model forward signature must be preserved or migrated with explicit approval | P0 | Pre-migration | 1 | 6 | Model interface compatibility tests | Planned | High |

---

## Phase 2 Step 8 — Engineering Standards Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-ENG-001 | All Python code must use type hints on public functions and classes | P0 | Alpha | 2 | 8 | Static type-check (Phase 2 Step 9+) | Defined | Low |
| SOV-ENG-002 | All Python code must avoid bare `except:` and silent exception swallowing | P0 | Alpha | 2 | 8 | Code review + lint enforcement | Defined | Low |
| SOV-ENG-003 | All `torch.load()` calls must use `weights_only=True` | P0 | All | 2 | 8 | Code review + security scan | Defined | Critical |
| SOV-ENG-004 | TypeScript strict mode must be enabled in all TypeScript projects | P0 | Alpha | 3 | 15 | tsconfig review + CI type-check | Defined | Low |
| SOV-ENG-005 | Electron renderer `nodeIntegration` must remain disabled; `contextIsolation` must remain enabled | P0 | All | 3 | 15 | Security configuration audit | Defined | Critical |
| SOV-ENG-006 | All IPC channel names must be static string literals declared in the preload bridge | P0 | All | 3 | 15 | Code review + IPC audit | Defined | Critical |
| SOV-ENG-007 | All API and IPC contracts must include a `schema_version` field | P0 | Alpha | 3 | 15 | Contract validation tests | Defined | Medium |
| SOV-ENG-008 | All log messages must be structured and must not include secrets | P0 | All | 2 | 8 | Code review + log inspection | Defined | Critical |
| SOV-ENG-009 | All SQL queries must use parameterized queries | P0 | All | 4 | 22 | Code review + SAST | Defined | Critical |
| SOV-ENG-010 | Every database schema must have a tracked version; migrations must be transactional | P0 | Alpha | 4 | 22 | Migration tests | Defined | High |
| SOV-ENG-011 | Every agent must have a versioned manifest; agents may not expand tool permissions at runtime | P0 | Alpha | 6 | 37 | Agent manifest validation tests | Defined | Critical |
| SOV-ENG-012 | Every tool must have a versioned manifest; every execution must create an audit event | P0 | Alpha | 7 | 44 | Tool audit verification tests | Defined | Critical |
| SOV-ENG-013 | Provider SDK code must remain inside adapters; all provider calls blocked in local-only mode | P0 | Alpha | 5 | 30 | Provider isolation tests | Defined | Critical |
| SOV-ENG-014 | Tests must not be deleted or weakened to make a change pass | P0 | All | 2 | 8 | Code review | Defined | Critical |
| SOV-ENG-015 | Every bug fix must include a regression test | P0 | All | 2 | 8 | PR review checklist | Defined | High |
| SOV-ENG-016 | New dependency additions require approval and license verification | P0 | All | 2 | 8 | Dependency review process | Defined | Medium |
| SOV-ENG-017 | Circular dependencies are forbidden at every level | P0 | All | 2 | 8 | Dependency graph analysis | Defined | High |
| SOV-ENG-018 | Every public function and class must have a docstring | P0 | Alpha | 2 | 8 | Docstring lint | Defined | Low |
| SOV-ENG-019 | Every implementation step must produce a completion report; AI agents may not self-approve | P0 | All | 2 | 8 | Step completion review | Defined | High |
| SOV-ENG-020 | WCAG 2.2 AA is the accessibility target; keyboard navigation required for all interactions | P0 | Beta | 17 | 104 | Accessibility audit | Defined | High |

---

## Phase 2 Step 9 — AI Agent Governance Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-AGI-001 | AGENTS.md must exist at the repository root as the universal agent authority | P0 | All | 2 | 9 | File existence check | Defined | Medium |
| SOV-AGI-002 | All AI coding agents must read AGENTS.md before any repository work | P0 | All | 2 | 9 | Code review + agent protocol | Defined | High |
| SOV-AGI-003 | Provider compatibility files must not override AGENTS.md | P0 | All | 2 | 9 | Instruction precedence review | Defined | High |
| SOV-AGI-004 | Instruction precedence must be documented and followed | P0 | All | 2 | 9 | Protocol audit | Defined | High |
| SOV-AGI-005 | Every agent must read the repository before editing (inspect-before-edit) | P0 | All | 2 | 9 | Protocol enforcement | Defined | High |
| SOV-AGI-006 | Every implementation agent must run baseline tests before changes | P0 | All | 2 | 9 | Completion report review | Defined | Critical |
| SOV-AGI-007 | Every agent must identify protected systems before editing | P0 | All | 2 | 9 | Protocol enforcement | Defined | Critical |
| SOV-AGI-008 | Every agent must produce a completion report | P0 | All | 2 | 9 | Completion report existence | Defined | High |
| SOV-AGI-009 | Implementers and reviewers must be separate agents for high-risk changes | P0 | All | 2 | 9 | Review process audit | Defined | Critical |
| SOV-AGI-010 | Review agents must begin in read-only mode | P0 | All | 2 | 9 | Protocol enforcement | Defined | High |
| SOV-AGI-011 | Multiple agents must not edit the same branch simultaneously | P0 | All | 2 | 9 | Branch isolation enforcement | Defined | Critical |
| SOV-AGI-012 | UI changes must include screenshots and visual verification | P0 | Alpha | 3 | 15 | Review report check | Defined | High |
| SOV-AGI-013 | High-risk changes must have independent review | P0 | All | 2 | 9 | Review process audit | Defined | Critical |
| SOV-AGI-014 | Remote push requires explicit project-owner approval | P0 | All | 2 | 9 | Git policy enforcement | Defined | Critical |
| SOV-AGI-015 | External AI calls from repository work require explicit approval | P0 | All | 2 | 9 | Protocol enforcement | Defined | High |
| SOV-AGI-016 | Agents must not begin the next roadmap step automatically | P0 | All | 2 | 9 | Step boundary enforcement | Defined | High |
| SOV-AGI-017 | Repository documentation is authoritative — not chat memory | P0 | All | 2 | 9 | Protocol enforcement | Defined | Medium |
| SOV-AGI-018 | Existing repository evidence overrides agent assumptions | P0 | All | 2 | 9 | Protocol enforcement | Defined | Medium |
| SOV-AGI-019 | ForgeMind protection rules must be explicit in agent instructions | P0 | All | 2 | 9 | AGENTS.md review | Defined | Critical |
| SOV-AGI-020 | Secret redaction is required — no credentials in code, logs, or documentation | P0 | All | 2 | 9 | Secret scan + review | Defined | Critical |

---

## Phase 2 Step 10 — Configuration and Environment Management Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-CFG-001 | Supported environment names are development, test, and production | P0 | All | 2 | 10 | Profile file existence | Defined | Low |
| SOV-CFG-002 | All Sovereign environment variables must use the SOVEREIGN_ prefix | P0 | All | 2 | 10 | Catalog prefix validation | Defined | Medium |
| SOV-CFG-003 | Tracked configuration profiles must validate against runtime-config.schema.json | P0 | All | 2 | 10 | Schema validation | Defined | Medium |
| SOV-CFG-004 | local_only must default to true in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Critical |
| SOV-CFG-005 | network_enabled must default to false in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Critical |
| SOV-CFG-006 | telemetry_enabled must default to false in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Critical |
| SOV-CFG-007 | Backend host must default to 127.0.0.1 in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Critical |
| SOV-CFG-008 | Backend port must default to 0 (ephemeral) in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Medium |
| SOV-CFG-009 | auto_download_models must default to false in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | High |
| SOV-CFG-010 | auto_apply_migrations must default to false in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | High |
| SOV-CFG-011 | unsigned_plugins_allowed must default to false in all tracked profiles | P0 | All | 2 | 10 | Profile safety check | Defined | Critical |
| SOV-CFG-012 | Real .env files must not be tracked in Git | P0 | All | 2 | 10 | .gitignore validation | Defined | Critical |
| SOV-CFG-013 | .env.example must not contain provider API keys or credentials | P0 | All | 2 | 10 | Secret scan | Defined | Critical |
| SOV-CFG-014 | config/local.json must be ignored by Git | P0 | All | 2 | 10 | .gitignore validation | Defined | High |
| SOV-CFG-015 | Secrets must not appear in tracked configuration, documentation, or tests | P0 | All | 2 | 10 | Secret scan + review | Defined | Critical |
| SOV-CFG-016 | Configuration validation must run before starting dependent services | P0 | Alpha | 3 | 15 | Startup validation test | Planned | High |
| SOV-CFG-017 | Unknown configuration keys must be rejected or warned | P0 | Alpha | 3 | 15 | Validation test | Planned | Medium |
| SOV-CFG-018 | Invalid explicit values must fail with an error, not silently fall back | P0 | Alpha | 3 | 15 | Validation test | Planned | High |
| SOV-CFG-019 | Configuration error messages must include source, key, and remediation | P0 | Alpha | 3 | 15 | Error message review | Planned | Medium |
| SOV-CFG-020 | Cross-platform path handling must use runtime platform utilities | P0 | Alpha | 3 | 15 | Cross-platform test | Planned | High |
| SOV-CFG-021 | Test profile must use test doubles and isolated temp storage | P0 | All | 2 | 10 | Profile safety check | Defined | High |
| SOV-CFG-022 | Production debug tracebacks must be disabled (false) | P0 | All | 2 | 10 | Profile safety check | Defined | Medium |
| SOV-CFG-023 | Renderer process must never receive secret values | P0 | Alpha | 3 | 15 | Security architecture review | Planned | Critical |
| SOV-CFG-024 | Security invariants must not be weakened through any override source | P0 | All | 2 | 10 | Security invariant test | Planned | Critical |

---

## Phase 2 Step 11 — Dependency and Version Management Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-DEP-001 | pnpm must be used as the Node package manager | P0 | All | 2 | 12 | Workspace configuration review | Planned | Medium |
| SOV-DEP-002 | pnpm workspaces must be used for Node workspace management | P0 | All | 2 | 12 | Workspace configuration review | Planned | Medium |
| SOV-DEP-003 | Corepack must activate the exact pnpm version | P0 | All | 2 | 12 | packageManager field verification | Planned | Medium |
| SOV-DEP-004 | uv must be used as the Python dependency management tool | P0 | All | 2 | 12 | Python project configuration review | Planned | Medium |
| SOV-DEP-005 | Python backend must use PEP 621 metadata in pyproject.toml | P0 | All | 2 | 12 | pyproject.toml structure review | Planned | Low |
| SOV-DEP-006 | Node.js must use a supported active LTS release line | P0 | All | 2 | 12 | Toolchain version declaration review | Planned | Medium |
| SOV-DEP-007 | One exact Node.js patch version must be recorded for CI reproducibility | P0 | All | 2 | 12 | Version declaration file review | Planned | Medium |
| SOV-DEP-008 | Python CPython version range must include >=3.10 | P0 | All | 2 | 12 | pyproject.toml requires-python review | Planned | Low |
| SOV-DEP-009 | One exact Python patch version must be recorded for CI reproducibility | P0 | All | 2 | 12 | Version declaration file review | Planned | Medium |
| SOV-DEP-010 | Exact pnpm version must be declared via Corepack | P0 | All | 2 | 12 | packageManager field review | Planned | Medium |
| SOV-DEP-011 | Exact uv version must be documented for lockfile generation | P0 | All | 2 | 12 | Tool documentation review | Planned | Medium |
| SOV-DEP-012 | pnpm-lock.yaml must be committed to the repository | P0 | All | 2 | 12 | Git repository check | Planned | High |
| SOV-DEP-013 | uv.lock must be committed to the repository | P0 | All | 2 | 12 | Git repository check | Planned | High |
| SOV-DEP-014 | CI and release builds must use frozen install mode | P0 | Alpha | 2 | 12 | CI configuration review | Planned | Critical |
| SOV-DEP-015 | Every dependency must have an identified owner manifest | P0 | All | 2 | 11 | Dependency inventory review | Defined | Medium |
| SOV-DEP-016 | No dependency may use * or latest as version specifier | P0 | All | 2 | 12 | Manifest review | Planned | High |
| SOV-DEP-017 | Optional AI runtimes must not be in the default installation group | P0 | All | 3 | 15 | Installation test | Planned | High |
| SOV-DEP-018 | Provider SDKs must be optional and isolated from domain code | P0 | All | 5 | 30 | Architecture review | Planned | High |
| SOV-DEP-019 | Git URL and direct-URL dependencies prohibited by default | P0 | All | 2 | 11 | Manifest review | Defined | High |
| SOV-DEP-020 | License review required before adopting any new dependency | P0 | All | 2 | 11 | Change proposal review | Defined | High |
| SOV-DEP-021 | Provenance review required before adopting any new dependency | P0 | All | 2 | 11 | Change proposal review | Defined | High |
| SOV-DEP-022 | Security review required before adopting any new dependency | P0 | All | 2 | 11 | Change proposal review | Defined | Critical |
| SOV-DEP-023 | ForgeMind dependency files must not be modified without migration approval | P0 | All | 2 | 11 | Git diff review | Defined | Critical |
| SOV-DEP-024 | Dependency change proposals required for all additions and major upgrades | P0 | All | 2 | 11 | Change proposal existence | Defined | High |

---

## Phase 2 Step 12 — Bootstrap and Baseline Test Requirements

| Req ID | Requirement | Priority | Stage | Owner Phase | Owner Step | Verification | Status | Risk |
|---|---|---|---|---|---|---|---|---|
| SOV-BOO-001 | Node.js 26.6.0 must be declared in .node-version | P0 | All | 2 | 12 | File content check | Implemented | Low |
| SOV-BOO-002 | Python 3.14.6 must be declared in .python-version | P0 | All | 2 | 12 | File content check | Implemented | Low |
| SOV-BOO-003 | Root package.json must be private with pnpm@11.20.0 | P0 | All | 2 | 12 | Workspace contract test | Implemented | Medium |
| SOV-BOO-004 | pnpm-workspace.yaml must include apps/* and packages/* | P0 | All | 2 | 12 | Workspace contract test | Implemented | Low |
| SOV-BOO-005 | pnpm-lock.yaml must be committed | P0 | All | 2 | 12 | Lockfile existence test | Implemented | High |
| SOV-BOO-006 | Backend pyproject.toml must exist in non-package mode | P0 | All | 2 | 12 | Toolchain contract test | Implemented | Medium |
| SOV-BOO-007 | Backend Python range must be >=3.14,<3.16 | P0 | All | 2 | 12 | Toolchain contract test | Implemented | Medium |
| SOV-BOO-008 | uv.lock must be committed | P0 | All | 2 | 12 | Lockfile existence test | Implemented | High |
| SOV-BOO-009 | Bootstrap utility must use stdlib only | P0 | All | 2 | 12 | Code review | Implemented | Medium |
| SOV-BOO-010 | Bootstrap default mode must be read-only with no network | P0 | All | 2 | 12 | Bootstrap CLI test | Implemented | High |
| SOV-BOO-011 | Foundation tests must pass with 0 failures | P0 | All | 2 | 12 | Foundation test run | Implemented | Critical |
| SOV-BOO-012 | Legacy ForgeMind tests must show no regression | P0 | All | 2 | 12 | Legacy test run | Implemented | Critical |
| SOV-BOO-013 | No runtime application dependency added in Step 12 | P0 | All | 2 | 12 | Toolchain contract test | Implemented | Critical |
| SOV-BOO-014 | No real secrets added in Step 12 | P0 | All | 2 | 12 | Secret protection test | Implemented | Critical |
| SOV-BOO-015 | No desktop source created in Step 12 | P0 | All | 2 | 12 | Workspace contract test | Implemented | High |
| SOV-BOO-016 | No ForgeMind dependency files modified | P0 | All | 2 | 12 | Legacy preservation test | Implemented | Critical |
| SOV-BOO-017 | Lockfiles must be reproducible | P0 | All | 2 | 12 | Lockfile reproducibility check | Implemented | High |
| SOV-BOO-018 | Bootstrap sync must refuse to run with dirty tree | P0 | All | 2 | 12 | Bootstrap CLI test | Implemented | High |

---

## Requirement Summary

| Category | P0 Count | P1 Count | P2 Count | Deferred | Research | Restricted | Total |
|---|---|---|---|---|---|---|---|
| PRD (Product) | 9 | 0 | 0 | 0 | 0 | 0 | 9 |
| USR (User) | 6 | 0 | 0 | 0 | 0 | 0 | 6 |
| LOC (Local) | 5 | 0 | 0 | 0 | 0 | 0 | 5 |
| MDL (Model) | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| AGT (Agent) | 12 | 0 | 0 | 0 | 0 | 0 | 12 |
| TLS (Tools) | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| MEM (Memory) | 8 | 0 | 0 | 0 | 0 | 0 | 8 |
| SEC (Security) | 9 | 0 | 0 | 0 | 0 | 0 | 9 |
| PRV (Privacy) | 8 | 0 | 0 | 0 | 0 | 0 | 8 |
| UIX (UI/UX) | 8 | 0 | 0 | 0 | 0 | 0 | 8 |
| LAB (Model Lab) | 8 | 0 | 0 | 0 | 0 | 0 | 8 |
| TST (Testing) | 7 | 0 | 0 | 0 | 0 | 0 | 7 |
| OPS (Operations) | 5 | 0 | 0 | 0 | 0 | 0 | 5 |
| REL (Release) | 5 | 0 | 0 | 0 | 0 | 0 | 5 |
| DOC (Documentation) | 7 | 0 | 0 | 0 | 0 | 0 | 7 |
| ACC (Accessibility) | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| CMP (Compatibility) | 6 | 0 | 0 | 0 | 0 | 0 | 6 |
| ENG (Engineering Standards) | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| AGI (AI Agent Governance) | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| CFG (Configuration Management) | 24 | 0 | 0 | 0 | 0 | 0 | 24 |
| DEP (Dependency Management) | 24 | 0 | 0 | 0 | 0 | 0 | 24 |
| BOO (Bootstrap and Baseline) | 18 | 0 | 0 | 0 | 0 | 0 | 18 |
| **Total** | **232** | **0** | **0** | **0** | **0** | **0** | **232** |

> **Note:** 20 AI agent governance requirements (SOV-AGI-001 through SOV-AGI-020) added in Phase 2 Step 9.

> **Note:** P1, P2, Deferred, Research, and Restricted requirements will be added in
> Phase 1 Step 5 and implementation phases as architecture and implementation details
> are confirmed. This traceability document captures the P0 mandatory baseline.

---

## Validation Notes

- All 126 requirement IDs are unique
- All IDs use approved category prefixes
- All P0 requirements have owner phase and step assigned
- All P0 requirements have a defined verification method
- No deferred feature is listed as P0 mandatory
- Restricted features (finance, legal, healthcare, cybersecurity agents) are covered
  under SOV-AGT with restricted status noted in `MVP_AND_RELEASE_BOUNDARIES.md`
- ForgeMind Model Lab compatibility requirements map to Phase 1 Step 6 (migration)
  and Phase 15 Step 93 (desktop integration)
- Security hardening maps to Phase 16
- Quality and accessibility hardening maps to Phase 17
- Packaging maps to Phase 18
