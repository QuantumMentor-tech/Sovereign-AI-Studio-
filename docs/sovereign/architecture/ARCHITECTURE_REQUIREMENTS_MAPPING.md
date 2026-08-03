# Architecture Requirements Mapping

> **Status:** Blueprint — Phase 1 Step 5
> Every P0 requirement from `REQUIREMENTS_TRACEABILITY.md` is mapped to at least one architectural component.

---

## Mapping Table

| Req ID | Requirement (summary) | Architecture Component(s) | Interface / Boundary | Verification Phase | Status |
|---|---|---|---|---|---|
| SOV-PRD-001 | Cross-platform desktop application | SVC-DSK-001 (Electron Main), SVC-DSK-003 (Renderer) | Desktop layer | Phase 10 | Planned |
| SOV-PRD-002 | Local-first operating mode as default | SVC-BCK-005 (Policy Engine), ADR-012 | Policy Engine / local-only mode | Phase 10 | Planned |
| SOV-PRD-003 | No mandatory cloud account | SVC-BCK-005, SVC-MDL-007 (Provider Gateway) | Policy Engine | Phase 10 | Planned |
| SOV-PRD-004 | ForgeMind CLI remains functional | SVC-INT-003 (CLI Coexistence), SVC-INT-001 (Compat Adapter) | Legacy boundary | Phase 14 | Planned |
| SOV-PRD-005 | Unified workspace for professional tasks | SVC-DSK-003 (Renderer), SVC-BCK-001 (API Gateway) | Desktop + Backend boundary | Phase 11 | Planned |
| SOV-PRD-006 | Projects and workspaces with persistent context | SVC-DAT-001 (Application DB), SVC-BCK-001 | Data layer | Phase 4 | Planned |
| SOV-PRD-007 | Installable packages for all platforms | Cross-platform packaging | CROSS_PLATFORM_AND_PACKAGING_ARCHITECTURE | Phase 18 | Planned |
| SOV-PRD-008 | Onboarding for new users | SVC-DSK-003 (Renderer) | Desktop UI | Phase 18 | Planned |
| SOV-PRD-009 | Scope changes require impact review | DECISION_LEDGER, scope change process | Governance | Ongoing | Planned |
| SOV-USR-001 | Seven defined user persona groups | All user-facing components | Desktop + Backend | Phase 11 | Planned |
| SOV-USR-002 | Users can stop or cancel any operation | SVC-BCK-012 (Job Manager), SVC-SEC-007 (Emergency Stop) | Job lifecycle | Phase 10 | Planned |
| SOV-USR-003 | Users can review tool permissions | SVC-DSK-003 (Renderer), SVC-SEC-006 (Permission Registry) | Desktop UI + Permission Registry | Phase 7 | Planned |
| SOV-USR-004 | Users can view task history | SVC-BCK-012 (Job Manager), SVC-DAT-004 (Audit Store) | Job + Audit layer | Phase 4 | Planned |
| SOV-USR-005 | Users can recover from failed agent changes | SVC-BCK-010 (Recovery Manager), SVC-TLS-003 (File write + restore) | Recovery boundary | Phase 7 | Planned |
| SOV-USR-006 | Users see which agent and model handled task | SVC-BCK-011 (Audit Recorder), SVC-DSK-003 (Renderer) | Audit + Desktop | Phase 6 | Planned |
| SOV-LOC-001 | Local-only mode blocks all external calls | SVC-BCK-005 (Policy Engine), ADR-012 | Policy Engine | Phase 10 | Planned |
| SOV-LOC-002 | Core features work without network | SVC-BCK-005, SVC-MDL-002 (Model Adapter) | Policy + Model layer | Phase 10 | Planned |
| SOV-LOC-003 | Local-only mode independently testable | SVC-BCK-005, test infrastructure | Policy Engine | Phase 10 | Planned |
| SOV-LOC-004 | External provider use is opt-in | SVC-MDL-007 (Provider Gateway), SVC-BCK-005 | Provider + Policy boundary | Phase 5 | Planned |
| SOV-LOC-005 | Platform works on CPU-only hardware | SVC-MDL-002 (Model Adapter), platform detection | Model Runtime | Phase 5 | Planned |
| SOV-MDL-001 | Model registry for managing local models | SVC-MDL-001 (Model Registry) | Model layer | Phase 5 | Planned |
| SOV-MDL-002 | At least one local model format loadable | SVC-MDL-003 (llama.cpp-compat Runtime) | Model Runtime | Phase 5 | Planned |
| SOV-MDL-003 | Models load/unload without restart | SVC-MDL-001, SVC-MDL-002 | Model Registry + Adapter | Phase 5 | Planned |
| SOV-MDL-004 | Streaming generation functional | SVC-MDL-002, streaming architecture | Model Adapter boundary | Phase 5 | Planned |
| SOV-MDL-005 | Generation is cancellable | SVC-BCK-012 (Job Manager), SVC-MDL-002 | Job + Model boundary | Phase 5 | Planned |
| SOV-MDL-006 | Context limits enforced | SVC-MDL-002 (token counting) | Model Adapter | Phase 5 | Planned |
| SOV-MDL-007 | Hardware detection reports resources | SVC-OPS-004, platform adapter | Platform adapter | Phase 4 | Planned |
| SOV-MDL-008 | No core feature requires external provider | SVC-BCK-005, SVC-MDL-002 | Policy + Model | Phase 10 | Planned |
| SOV-MDL-009 | Provider keys encrypted at rest | SVC-DAT-002 (Secret Store), ADR-009 | Secret Store boundary | Phase 4 | Planned |
| SOV-MDL-010 | Provider usage controls configurable | SVC-MDL-007 (Provider Gateway) | Provider layer | Phase 5 | Planned |
| SOV-AGT-001 | Agent registry | SVC-AGT-001 | Agent layer | Phase 6 | Planned |
| SOV-AGT-002 | Sovereign Assistant at MVP | SVC-AGT-003, SVC-BCK-008 (Executor) | Agent engine | Phase 11 | Planned |
| SOV-AGT-003 | Sovereign Coder at MVP | SVC-AGT-004, SVC-TLS-006/007 (Git tools) | Agent + Tool boundary | Phase 11 | Planned |
| SOV-AGT-004 | Sovereign Writer at MVP | SVC-AGT-005 | Agent engine | Phase 11 | Planned |
| SOV-AGT-005 | Sovereign Business at MVP | SVC-AGT-006, SVC-TLS-011/012 (Email tools) | Agent + Tool boundary | Phase 11 | Planned |
| SOV-AGT-006 | Sovereign Research at MVP | SVC-AGT-007, SVC-MEM-006 (Retrieval) | Agent + RAG boundary | Phase 11 | Planned |
| SOV-AGT-007 | Sovereign Market at MVP | SVC-AGT-008 | Agent engine | Phase 11 | Planned |
| SOV-AGT-008 | All MVP agents pass benchmarks | SVC-AGT-002..008, evaluation infrastructure | Evaluation | Phase 11 | Planned |
| SOV-AGT-009 | Agents require approval for destructive actions | SVC-BCK-005 (Policy Engine), SVC-BCK-007 (Executor) | Policy + Execution boundary | Phase 6 | Planned |
| SOV-AGT-010 | Agents cannot expand own permissions | SVC-SEC-006 (Permission Registry), SVC-BCK-005 | Permission boundary | Phase 7 | Planned |
| SOV-AGT-011 | Agents disclose uncertainty | SVC-BCK-007 (Confidence Evaluator) | Confidence boundary | Phase 8 | Planned |
| SOV-AGT-012 | Individual agents disableable | SVC-AGT-001 (Agent Registry) | Agent Registry | Phase 6 | Planned |
| SOV-TLS-001 | Tool registry | SVC-TLS-001 | Tool layer | Phase 7 | Planned |
| SOV-TLS-002 | Read-only and write permissions distinct | SVC-TLS-001, permission class model | Tool + Permission boundary | Phase 7 | Planned |
| SOV-TLS-003 | File tool workspace-scoped | SVC-TLS-002/003 (File tools) | Tool sandbox | Phase 7 | Planned |
| SOV-TLS-004 | Terminal sandboxed | SVC-TLS-005 (Terminal Worker) | Tool sandbox | Phase 7 | Planned |
| SOV-TLS-005 | Git commit requires approval | SVC-TLS-007 (Git write), SVC-BCK-005 | Tool + Policy boundary | Phase 7 | Planned |
| SOV-TLS-006 | Tool timeouts enforced | SVC-TLS-001, all tool workers | Tool worker | Phase 7 | Planned |
| SOV-TLS-007 | Tool cancellation leaves no corrupt state | SVC-BCK-012, all tool workers | Job + Tool boundary | Phase 7 | Planned |
| SOV-TLS-008 | Audit events for all tool use | SVC-BCK-011 (Audit Recorder) | Audit boundary | Phase 7 | Planned |
| SOV-TLS-009 | Destructive actions show preview | SVC-DSK-003 (Renderer), SVC-BCK-005 | Desktop + Policy boundary | Phase 7 | Planned |
| SOV-TLS-010 | Rollback for file-change workflows | SVC-BCK-010 (Recovery), SVC-TLS-004 (File restore) | Recovery + Tool boundary | Phase 7 | Planned |
| SOV-MEM-001 | Conversation memory within session | SVC-MEM-001 | Memory layer | Phase 8 | Planned |
| SOV-MEM-002 | Long-term memory requires explicit action | SVC-MEM-002 | Memory layer | Phase 8 | Planned |
| SOV-MEM-003 | Project memory scoped per workspace | SVC-MEM-003 | Memory layer | Phase 8 | Planned |
| SOV-MEM-004 | Memory deletion immediate and complete | SVC-MEM-007, SVC-DAT-001 | Memory + Data boundary | Phase 8 | Planned |
| SOV-MEM-005 | Memory export available | SVC-MEM-007 | Memory API | Phase 8 | Planned |
| SOV-MEM-006 | Memory encrypted at rest | SVC-DAT-001, SVC-DAT-002 | Data layer | Phase 8 | Planned |
| SOV-MEM-007 | Local documents ingestable | SVC-MEM-005 (Ingestion) | Knowledge layer | Phase 8 | Planned |
| SOV-MEM-008 | Retrieval returns relevant results | SVC-MEM-006 (Retrieval), SVC-MEM-008 (Vector Index) | RAG boundary | Phase 8 | Planned |
| SOV-SEC-001 | No critical security findings at beta | SVC-SEC-* (security layer), threat model | Security review | Phase 16 | Planned |
| SOV-SEC-002 | No high severity without mitigation | SVC-SEC-* | Security review | Phase 16 | Planned |
| SOV-SEC-003 | Destructive actions require approval | SVC-BCK-005, SVC-SEC-006 | Policy + Permission boundary | Phase 7 | Planned |
| SOV-SEC-004 | Emergency stop halts all activity | SVC-SEC-007 | Emergency stop | Phase 10 | Planned |
| SOV-SEC-005 | Prompt injection test suite | SVC-SEC-004 (Injection Detector) | Security layer | Phase 9 | Planned |
| SOV-SEC-006 | Data exfiltration test suite | SVC-SEC-005 (Exfiltration Guard) | Security layer | Phase 9 | Planned |
| SOV-SEC-007 | Model quarantine | SVC-MDL-001 (quarantine state) | Model Registry | Phase 13 | Planned |
| SOV-SEC-008 | No hardcoded secrets | SVC-DAT-002, ADR-009 | All layers | All phases | Planned |
| SOV-SEC-009 | Threat model at beta | SECURITY_PRIVACY_AND_GOVERNANCE | Phase 16 | Phase 16 | Planned |
| SOV-PRV-001 | Local-only mode zero external requests | ADR-012, SVC-BCK-005 | Policy Engine | Phase 10 | Planned |
| SOV-PRV-002 | External transfers visible before execution | SVC-DSK-003 (Renderer), SVC-BCK-011 (Audit) | Desktop + Audit | Phase 5 | Planned |
| SOV-PRV-003 | No user data in training pipeline by default | SVC-BCK-005, no auto-training architecture | Policy Engine | Phase 8 | Planned |
| SOV-PRV-004 | API keys never in normal logs | SVC-SEC-001 (Token Manager), SVC-DAT-002 | Secret + Logging boundary | Phase 4 | Planned |
| SOV-PRV-005 | Provider credentials encrypted | SVC-DAT-002 (Secret Store), ADR-009 | Secret Store | Phase 4 | Planned |
| SOV-PRV-006 | No silent telemetry | Architecture principle — no telemetry component | All layers | Beta | Planned |
| SOV-PRV-007 | Privacy disclosure for external transfers | SVC-DSK-003, SVC-BCK-011 | Desktop + Audit | Phase 5 | Planned |
| SOV-PRV-008 | Audit logs not externally transmitted | SVC-DAT-004 (Audit Store) — local only | Audit boundary | Beta | Planned |
| SOV-UIX-001..007 | UI/UX requirements | SVC-DSK-003, SVC-DSK-004 (Design System) | Desktop UI | Phase 17 | Planned |
| SOV-LAB-001 | ForgeMind tests continue to pass | SVC-INT-001 (Compat Adapter), SVC-INT-003 | Legacy boundary | All phases | Planned |
| SOV-LAB-002..004 | Format compatibility (tokenizer/shard/checkpoint) | SVC-INT-001, ADR-011 | Legacy boundary | Pre-migration | Planned |
| SOV-LAB-005..008 | Model Lab desktop integration | SVC-INT-002 (Model Lab API) | Integration layer | Phase 14 | Planned |
| SOV-TST-001..007 | Test coverage requirements | Test infrastructure, all service tests | Testing boundary | Phase 17 | Planned |
| SOV-OPS-001..005 | Operations requirements | SVC-BCK-013, SVC-OPS-* | Operations boundary | Phase 4 | Planned |
| SOV-REL-001..005 | Release requirements | Release pipeline, all components | Release boundary | Phase 18 | Planned |
| SOV-DOC-001..007 | Documentation requirements | Documentation layer | Phase 11–18 | Planned |
| SOV-ACC-001..003 | Accessibility requirements | SVC-DSK-003, SVC-DSK-004 | Desktop UI | Phase 17 | Planned |
| SOV-CMP-001..006 | ForgeMind compatibility | SVC-INT-001, ADR-011 | Legacy boundary | Pre-migration | Planned |

---

## Orphaned Requirements Check

No orphaned requirements detected. All 126 P0 requirements from `REQUIREMENTS_TRACEABILITY.md`
map to at least one architectural component defined in the Component and Service Catalog or
a documented architectural boundary.
