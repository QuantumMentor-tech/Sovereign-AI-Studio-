# Architecture Risk Register

> **Status:** Blueprint — Phase 1 Step 5

Risk IDs: `ARCH-RISK-<NUMBER>`
Severity: Critical / High / Medium / Low
Likelihood: High / Medium / Low

---

| Risk ID | Category | Severity | Likelihood | Description | Impact | Mitigation | Owner Phase |
|---|---|---|---|---|---|---|---|
| ARCH-RISK-001 | Electron security | High | Medium | Renderer process compromised via XSS or malicious content injection | Provider secrets or user data exposed; arbitrary code execution | Context isolation, CSP, no Node integration, typed preload allowlist | Phase 3 |
| ARCH-RISK-002 | Renderer compromise | High | Low | Compromised preload bridge exposes broad IPC access | Agent commands issued without user intent | Named typed commands only, no generic channel, input validation | Phase 3 |
| ARCH-RISK-003 | Backend exposure | Critical | Low | Backend binds to 0.0.0.0 or exposed to network | Platform accessible from local network; unauthorized access | Loopback-only binding enforced in startup code and tested | Phase 4 |
| ARCH-RISK-004 | Token leakage | Critical | Low | Session authentication token exposed in logs or renderer | Unauthorized access to backend | Token in memory only, never in logs, never in renderer | Phase 4 |
| ARCH-RISK-005 | Provider data transfer | High | Medium | Sensitive user data sent to external provider without consent | Privacy violation; data breach | Policy Engine checks before every provider call; user approval for sensitive data | Phase 5 |
| ARCH-RISK-006 | Tool escape | Critical | Medium | Tool worker escapes workspace scope; accesses unauthorized files | Unauthorized file modification; data theft | Workspace scope enforcement, process isolation, input validation | Phase 7 |
| ARCH-RISK-007 | Terminal injection | Critical | High | Command injection via crafted agent input in terminal tool | Arbitrary code execution on user machine | Command policy evaluation, allowlist, sandbox, preview before execution | Phase 7 |
| ARCH-RISK-008 | Plugin compromise | High | Medium | Malicious plugin accesses backend internals or user data beyond declared scope | Data exfiltration, unauthorized actions | Sandboxed execution, capability manifests, user approval, audit | Phase 13 |
| ARCH-RISK-009 | MCP trust | High | Medium | Malicious MCP server exposes harmful tools or exfiltrates data | Data leak, harmful tool execution | Explicit registration, capability validation, network approval, audit | Phase 13 |
| ARCH-RISK-010 | Model file security | High | Low | Malicious or tampered model file loaded | Arbitrary code execution via unsafe deserialization | File hash verification, format validation, quarantine support | Phase 5 |
| ARCH-RISK-011 | Checkpoint deserialization | High | Medium | `torch.load()` without `weights_only=True` executes arbitrary code | Arbitrary code execution | Use `weights_only=True` in all ForgeMind adapter code; document as known risk SEC-01/02 | Phase 14 |
| ARCH-RISK-012 | Memory leakage | Medium | Medium | Long-term memory contains sensitive information retained beyond user expectation | Privacy violation | Explicit opt-in, clear retention labels, immediate deletion, user inspection | Phase 8 |
| ARCH-RISK-013 | Vector index privacy | Medium | Low | Embedding vectors reconstruct original user text | Content reconstruction without direct file access | Local-only embeddings by default, encrypted index, deletion deletes vectors | Phase 8 |
| ARCH-RISK-014 | Database corruption | High | Low | SQLite file corrupted (power failure, concurrent write, migration bug) | Data loss; application failure | WAL mode, transaction boundaries, backup support, migration tests | Phase 4 |
| ARCH-RISK-015 | Migration failure | High | Medium | Schema migration fails on existing user database; data inaccessible | User data inaccessible; application won't start | Idempotent migrations, rollback plan per migration, pre-migration backup prompt | Phase 4 |
| ARCH-RISK-016 | Model runtime instability | High | High | Local model runtime crashes (OOM, segfault, CUDA error) | Backend crash; user session lost | Runtime worker isolation from main backend; health monitoring; graceful recovery | Phase 5 |
| ARCH-RISK-017 | GPU resource exhaustion | Medium | High | Model runtime consumes all GPU memory; system becomes unresponsive | Degraded system performance | Resource requirements declared in model profiles; OOM handling; unload before load | Phase 5 |
| ARCH-RISK-018 | Cross-platform divergence | Medium | High | Feature works on one platform but fails on another | Inconsistent user experience; platform-specific bugs | Platform adapters, CI builds on all three platforms, platform-specific test suites | Phase 10 |
| ARCH-RISK-019 | Legacy compatibility | High | Medium | Sovereign adapter breaks ForgeMind CLI, config schemas, or checkpoint format | ForgeMind pipeline non-functional; data inaccessible | Adapter wraps without modifying; ForgeMind tests run continuously; compatibility tests | Phase 14 |
| ARCH-RISK-020 | Packaging complexity | Medium | High | Python runtime bundling causes dependency conflicts or bloated installers | Installation failures; large install size | Careful dependency management, separate optional components, tested packaging | Phase 18 |
| ARCH-RISK-021 | Update security | High | Low | Auto-update mechanism delivers tampered update package | Arbitrary code on user machine | Signature verification before install, secure update channel, rollback support | Phase 18 |
| ARCH-RISK-022 | Audit log sensitivity | Medium | Medium | Audit log contains more user content than intended | Privacy exposure if log accessed | Structured logging with field-level redaction, no full prompt/response content by default | Phase 4 |
| ARCH-RISK-023 | Prompt injection | High | High | Malicious content in retrieved documents overrides agent instructions | Agent executes unintended actions | Instruction isolation, content labeling as external, output validation | Phase 9 |
| ARCH-RISK-024 | Data exfiltration via agent output | High | Medium | Agent embeds private user data in tool calls or external requests | Unauthorized data transfer | Output scanning, exfiltration test suite, network audit | Phase 9 |
| ARCH-RISK-025 | High-risk domain without oversight | Critical | Low | High-risk agent (medical/legal/financial) acts autonomously | Real-world harm to user | Restricted advisor mode enforced at architecture level, human-in-loop required | Phase 12 |
