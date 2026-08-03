# Dependency and Version Management Strategy

> **Status:** Defined — Phase 2 Step 11
> **Implementation start:** Phase 2 Step 12

---

## 1. Executive Summary

This document defines the complete dependency and version-management strategy for Sovereign AI Studio.
It selects the package managers, metadata standards, lockfiles, toolchain-version policy, dependency
classification, security and license policies, and update and removal processes that govern all
future Sovereign development work.

**Selected tools:**
- Node workspace: **pnpm** via **Corepack**
- Python backend: **uv** with **PEP 621** (`pyproject.toml`)
- Node lockfile: **pnpm-lock.yaml**
- Python lockfile: **uv.lock**

**No package manager is configured, no dependency is installed, and no lockfile is generated in Step 11.**

---

## 2. Goals

- Reproducible installations across developer machines, CI, and release environments
- Minimal, well-governed dependency footprint
- Clear ownership of every dependency
- Security and license review before adoption
- Isolated optional AI, GPU, and provider dependencies
- ForgeMind dependency baseline preserved unchanged
- Clean upgrade and removal procedures
- Offline installation capability at release time

---

## 3. Non-Goals

- Configuring package managers (Phase 2 Step 12)
- Creating package manifests (Phase 2 Step 12 and later)
- Installing any dependency (Phase 2 Step 12 and later)
- Generating lockfiles (Phase 2 Step 12 and later)
- Modifying ForgeMind dependency files (future migration step only)
- Configuring automated update bots (future CI phase)
- Creating offline distribution bundles (Phase 18)

---

## 4. Current ForgeMind Baseline

ForgeMind Studio uses:
- `requirements.txt`: numpy, torch, tokenizers, rich, safetensors, pytest
- `pyproject.toml`: PEP 621 metadata + pytest configuration (project.dependencies intentionally empty due to hardware-specific torch install)
- No lockfile
- No Node manifest

These files remain unchanged. The full baseline is recorded in:
[`FORGEMIND_DEPENDENCY_BASELINE.json`](FORGEMIND_DEPENDENCY_BASELINE.json)

---

## 5. Future Ecosystems

### Node and TypeScript

The desktop application, shared packages, and development tooling use the Node ecosystem.

| Package Location | Owner Phase |
|---|---|
| Root workspace (`package.json`, `pnpm-workspace.yaml`) | Step 12 |
| `apps/desktop/package.json` | Phase 3 |
| `packages/contracts/package.json` | Phase 3 |
| `packages/design-system/package.json` | Phase 3 |
| `packages/shared-config/package.json` | Step 12 |

### Python

The AI backend uses the Python ecosystem.

| Package Location | Owner Phase |
|---|---|
| `services/sovereign-backend/pyproject.toml` | Step 12 |
| `services/sovereign-backend/uv.lock` | Step 12 |

---

## 6. Node and pnpm Strategy

**Package manager:** pnpm
**Workspace strategy:** pnpm workspaces
**Activation:** Corepack (`packageManager` field in root `package.json`)

**Key rules:**
- Reviewed compatible ranges in manifests; exact graph committed in `pnpm-lock.yaml`
- No `*`, `latest`, or unbounded ranges
- Internal packages use `workspace:*` or stricter form (confirmed in Step 12)
- Pre-release versions require explicit approval
- Git URL dependencies prohibited by default
- Local path dependencies restricted to owned workspace packages
- Security-sensitive packages (Electron security, IPC, auth) use tighter ranges

Details: [`NODE_AND_DESKTOP_DEPENDENCY_POLICY.md`](NODE_AND_DESKTOP_DEPENDENCY_POLICY.md)

---

## 7. Python and uv Strategy

**Dependency manager:** uv
**Metadata standard:** PEP 621 (`pyproject.toml`)
**Lockfile:** `uv.lock`

**Key rules:**
- PEP 440 version specifiers; reviewed ranges with upper bounds for unstable APIs
- Direct dependencies only in `pyproject.toml`; exact resolution in `uv.lock`
- Optional dependency groups for AI runtimes, providers, and platform-specific packages
- Environment markers for OS, Python version, architecture
- AI runtimes not in the default installation group
- Provider SDKs are optional and isolated behind adapters
- Git and direct-URL dependencies prohibited by default
- ForgeMind dependencies governed by compatibility contract

Details: [`PYTHON_AND_AI_DEPENDENCY_POLICY.md`](PYTHON_AND_AI_DEPENDENCY_POLICY.md)

---

## 8. Workspace Ownership

Every package's manifest is owned by a specific implementation phase. No manifest may be created before its owner phase begins.

---

## 9. Dependency Classes

| Class | Description |
|---|---|
| `production` | Required for runtime operation |
| `development` | Development, testing, build tooling only |
| `optional-feature` | Enables an optional feature; not in default install |
| `platform-specific` | Platform or architecture restricted |
| `peer` | Compatibility declaration; used sparingly |
| `build-packaging` | Produces release artifacts |
| `test-only` | Tests only; never shipped |
| `legacy` | Belongs to ForgeMind; governed by compatibility contract |

---

## 10. Version-Specifier Policy Summary

| Ecosystem | Manifest | Lockfile |
|---|---|---|
| Node | Reviewed compatible ranges; no `*` or `latest` | Exact graph in `pnpm-lock.yaml` |
| Python | PEP 440 reviewed ranges; upper bounds where appropriate | Exact resolution in `uv.lock` |

---

## 11. Lockfile Policy Summary

- Lockfiles committed and reviewed
- Generated only with approved tool versions
- Never manually edited except documented emergency
- Every manifest change includes lockfile update
- CI and release builds use frozen install
- Merge conflicts regenerate — not hand-splice

Details: [`LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md`](LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md)

---

## 12. Toolchain-Version Policy Summary

| Tool | Policy |
|---|---|
| Node.js | One exact approved LTS patch (selected in Step 12) |
| pnpm | One exact version via Corepack (selected in Step 12) |
| Python | One exact preferred CPython patch (selected in Step 12) |
| uv | One approved version for lockfile generation (selected in Step 12) |

Details: [`TOOLCHAIN_VERSION_POLICY.md`](TOOLCHAIN_VERSION_POLICY.md)

---

## 13. Optional Runtime Strategy

- CPU-only baseline installs without GPU packages
- AI runtimes (PyTorch, llama.cpp, etc.) are optional groups
- CUDA, MPS, and accelerator packages are optional platform groups
- Provider SDKs are optional and isolated
- Unsupported combinations fail with actionable guidance

Details: [`OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md`](OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md)

---

## 14. Provider SDK Strategy

- Provider SDKs live in optional groups or per-provider optional groups
- Not imported by agents directly — use the provider adapter layer
- Not imported at startup
- Removable without affecting local-only mode
- No provider SDK added in Steps 11 or 12

---

## 15. Security Review

All security review requirements are in:
[`DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md`](DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md)

Key requirements:
- Review before every new package adoption
- High-risk category packages require additional review
- Critical and high vulnerabilities block release
- Install scripts reviewed
- Lockfiles must not contain credentials

---

## 16. License Review

- Every direct dependency must have a recorded license
- Preferred: MIT, Apache-2.0, BSD variants, ISC (pending legal review)
- Additional review: GPL family, AGPL, LGPL, source-available, non-commercial, custom, no license
- Package metadata does not replace source license review

---

## 17. Provenance

- Default registries: npm (Node), PyPI (Python)
- No unofficial mirrors without approval
- No credentials in dependency URLs
- Install scripts reviewed before adoption
- No piped remote script execution in bootstrap documentation

---

## 18. Registry Policy

Actual registry configuration deferred to Step 12.
- Official npm registry for Node
- Official PyPI for Python
- Private registries require documented ownership and credential policy

---

## 19. Offline Reproducibility

**Reproducibility levels R0–R5** defined in lockfile policy. Target:
- Development: R3 (fresh environment installs from lockfile)
- CI: R3+
- Release: R4 or R5 (cross-platform or offline bundle verified)

Offline bundles deferred to Phase 18.

---

## 20. Update Policy

| Type | Process |
|---|---|
| Patch | Groupable when low-risk; tests required |
| Minor | Changelog review, compatibility check, tests |
| Major | Dedicated proposal, project-owner approval |
| Security | Urgency does not skip testing; assess reachability |
| Toolchain | Separate from application dependencies |
| Model runtime | High risk — dedicated review |

---

## 21. Removal Policy

Full requirements in [`DEPENDENCY_CHANGE_WORKFLOW.md`](DEPENDENCY_CHANGE_WORKFLOW.md).
Key rule: confirm all usages removed, update manifests and lockfiles, verify clean install.

---

## 22. Automated Update Policy

No automated update bot configured in Step 11 or Step 12.
Selection deferred until CI and repository-hosting strategy are confirmed.

---

## 23. Supply-Chain Incident Response

Full response process in [`DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md`](DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md).
Key steps: stop installs, assess reachability, quarantine artifacts, rotate credentials, document and report.

---

## 24. Step 12 Handoff

Phase 2 Step 12 may implement:
- Root `package.json` with Corepack declaration
- `pnpm-workspace.yaml`
- Node toolchain version declaration
- Python toolchain version declaration
- `services/sovereign-backend/pyproject.toml` (empty or minimal)
- Initial lockfiles
- Clean installation validation
- Developer setup documentation baseline
- Baseline Sovereign test infrastructure

Step 12 must select the exact versions deferred in open questions DEP-OQ-001 through DEP-OQ-005.

---

## 25. Current Limitations

- Exact Node.js version not yet selected
- Exact Python version not yet selected
- Exact pnpm version not yet selected
- Exact uv version not yet selected
- No Sovereign package manifests exist
- No Sovereign lockfiles exist
- No automated dependency inventory
- No vulnerability scanner configured
- No update bot configured
- No offline bundle exists
- ForgeMind dependency migration not started

---

## 26. Approval Status

Strategy approved as recorded in the Decision Ledger (SOV-DEC-139 through SOV-DEC-158).
