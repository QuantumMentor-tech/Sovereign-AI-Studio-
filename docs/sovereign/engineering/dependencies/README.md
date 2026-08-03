# Sovereign AI Studio Dependency Governance

> **Status:** Phase 2 Step 11 — Strategy defined; no package manager or dependencies configured yet
> **Current Step:** Phase 2, Step 11: Dependency and Version Management Strategy
> **Next Step:** Phase 2, Step 12: Local Development Bootstrap and Baseline Tests

---

## 1. Purpose

This directory contains the authoritative dependency governance documentation for Sovereign AI Studio —
covering Node/TypeScript, Python/AI, toolchain versions, lockfiles, security, licensing, provenance,
optional hardware dependencies, update policy, and the change workflow.

> **Step 11 defines the dependency and version-management strategy. No package manager, dependency manifest, lockfile, dependency, update bot, or vulnerability scanner is configured by this step.**

---

## 2. Current Status

| Item | Status |
|---|---|
| Dependency strategy defined | ✅ Phase 2 Step 11 |
| ForgeMind baseline recorded | ✅ Phase 2 Step 11 |
| Node package manager selected (pnpm) | ✅ Phase 2 Step 11 |
| Python dependency tool selected (uv) | ✅ Phase 2 Step 11 |
| Node workspace configured | ❌ Phase 2 Step 12 |
| Python project configured | ❌ Phase 2 Step 12 |
| Lockfiles generated | ❌ Phase 2 Step 12 |
| Dependencies installed | ❌ Phase 2 Step 12 |

---

## 3. Approved Future Tools

| Ecosystem | Tool | Purpose |
|---|---|---|
| Node.js runtime | Supported LTS line (exact version in Step 12) | Desktop and shared packages |
| Node package manager | **pnpm** | Workspace dependency management |
| pnpm activation | **Corepack** | Consistent package-manager version |
| Python runtime | Supported CPython range (exact version in Step 12) | Backend and legacy ForgeMind |
| Python dependency manager | **uv** | Fast, reproducible Python dependency resolution |
| Python metadata standard | **PEP 621** | Future `pyproject.toml` for the Sovereign backend |
| Node lockfile | `pnpm-lock.yaml` | Committed exact Node dependency graph |
| Python lockfile | `uv.lock` | Committed exact Python dependency graph |

---

## 4. Legacy ForgeMind Dependencies

ForgeMind dependency files remain unchanged and are governed by the compatibility contract.

| File | Type | Status |
|---|---|---|
| `requirements.txt` | pip requirements | Unchanged — authoritative for ForgeMind |
| `pyproject.toml` | PEP 621 project metadata + pytest config | Unchanged — authoritative for ForgeMind |

Direct ForgeMind runtime dependencies: numpy, torch, tokenizers, rich, safetensors
Development dependency: pytest

See: [`FORGEMIND_DEPENDENCY_BASELINE.json`](FORGEMIND_DEPENDENCY_BASELINE.json)

---

## 5. Node and Desktop Policy

See: [`NODE_AND_DESKTOP_DEPENDENCY_POLICY.md`](NODE_AND_DESKTOP_DEPENDENCY_POLICY.md)

Key rules:
- Reviewed compatible ranges in manifests; exact graph in `pnpm-lock.yaml`
- No `*`, `latest`, or unbounded ranges
- Internal packages use `workspace:*` or stricter form (confirmed in Step 12)
- Pre-release versions require explicit approval
- Git dependencies prohibited by default

---

## 6. Python and AI Policy

See: [`PYTHON_AND_AI_DEPENDENCY_POLICY.md`](PYTHON_AND_AI_DEPENDENCY_POLICY.md)

Key rules:
- PEP 440 specifiers; PEP 621 metadata
- AI runtimes (PyTorch, llama.cpp, etc.) are optional groups — not in the default install
- Provider SDKs are isolated and optional
- Platform markers for OS and architecture differences
- Environment markers, not marker complexity to conceal unsupported combinations

---

## 7. Toolchain Versions

See: [`TOOLCHAIN_VERSION_POLICY.md`](TOOLCHAIN_VERSION_POLICY.md)

- Node.js: one exact approved LTS patch (selected in Step 12)
- Python: one exact preferred CPython patch (selected in Step 12)
- pnpm: one exact version via Corepack (selected in Step 12)
- uv: one approved version for lockfile generation (selected in Step 12)

---

## 8. Lockfiles

See: [`LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md`](LOCKFILE_REPRODUCIBILITY_AND_OFFLINE_POLICY.md)

- Lockfiles are committed
- Generated only with approved tool versions
- Never manually edited
- CI and release builds use frozen install
- Merge conflicts must regenerate — not hand-splice

---

## 9. Security and Licensing

See: [`DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md`](DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md)

- Security review before every new dependency
- License review for every direct dependency
- Provenance verification on adoption
- Supply-chain incident response documented

---

## 10. Optional Dependencies

See: [`OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md`](OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md)

- CPU-only baseline must install without GPU packages
- CUDA, MPS, and accelerator packages are optional groups
- Platform-specific packages use explicit markers
- Unsupported combinations fail with actionable guidance

---

## 11. Change Workflow

See: [`DEPENDENCY_CHANGE_WORKFLOW.md`](DEPENDENCY_CHANGE_WORKFLOW.md)
Template: [`DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md`](DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md)

Every dependency addition, upgrade, or removal requires the approved workflow.

---

## 12. Templates and Manifests

| File | Purpose |
|---|---|
| [`DEPENDENCY_MANAGEMENT_MANIFEST.json`](DEPENDENCY_MANAGEMENT_MANIFEST.json) | Machine-readable strategy manifest |
| [`FORGEMIND_DEPENDENCY_BASELINE.json`](FORGEMIND_DEPENDENCY_BASELINE.json) | Current ForgeMind dependency baseline |
| [`DEPENDENCY_INVENTORY_TEMPLATE.json`](DEPENDENCY_INVENTORY_TEMPLATE.json) | Template for future dependency inventories |
| [`DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md`](DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md) | Change proposal template |
| [`DEPENDENCY_AND_VERSION_MANAGEMENT_STRATEGY.md`](DEPENDENCY_AND_VERSION_MANAGEMENT_STRATEGY.md) | Full strategy document |
