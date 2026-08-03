# Lockfile, Reproducibility, and Offline Installation Policy

> **Status:** Defined — Phase 2 Step 11
> **Implementation:** Lockfiles created in Phase 2 Step 12

---

## 1. Purpose

This document defines the lockfile commitment rules, reproducibility requirements, and
offline installation planning for Sovereign AI Studio.

---

## 2. Required Lockfiles

| Ecosystem | Lockfile | Location | Owner Step |
|---|---|---|---|
| Node (pnpm) | `pnpm-lock.yaml` | Repository root | Step 12 |
| Python (uv) | `uv.lock` | `services/sovereign-backend/` (confirmed in Step 12) | Step 12 |

---

## 3. Lockfile Rules

**Generation:**
- Generate lockfiles only with the approved tool version (see `TOOLCHAIN_VERSION_POLICY.md`).
- Never generate a lockfile with an unapproved or developer-untracked tool version.

**Commitment:**
- Commit all approved lockfiles to the repository.
- Lockfiles are part of the approved codebase — not generated artifacts.

**Manual editing:**
- Never manually edit lockfiles except in a documented emergency recovery procedure.
- If manual editing is necessary, document the reason, affected package, and intended result.
- Regenerate the lockfile from scratch to verify the manual edit produces the same result.

**Manifest/lockfile consistency:**
- Every manifest change (add, upgrade, or remove a dependency) must include the corresponding lockfile change.
- A manifest change without a lockfile update is an incomplete change.
- A lockfile-only change requires a written explanation.

**Lockfile diff review:**
- Review unexpected large lockfile churn before approving.
- Large unexpected churn in a lockfile indicates an unintended dependency change or tool version mismatch.

**Security:**
- Lockfiles must not contain credentials or authentication tokens.
- Lockfiles must not reference unapproved private registries.

**Platform markers:**
- Lockfiles must preserve environment markers for platform-specific dependencies.
- Cross-platform lockfiles must be validated on all supported operating systems.

**Merge conflicts:**
- Lockfile merge conflicts must be regenerated with the approved tool — not hand-spliced casually.
- A hand-spliced lockfile may contain incorrect dependency resolutions.

---

## 4. Frozen Install Rules

**CI and release builds must use frozen or locked installation:**

| Ecosystem | Frozen-install mechanism |
|---|---|
| Node / pnpm | `pnpm install --frozen-lockfile` |
| Python / uv | `uv sync --frozen` or equivalent |

Failure to match the lockfile must fail the build rather than silently resolving new versions.

A developer installation that differs from the committed lockfile is not an approved release environment.

---

## 5. Reproducibility Policy

Reproducibility requires more than lockfiles. The following must be recorded for a fully reproducible environment:

| Item | Required for R2+ |
|---|---|
| Operating system | ✅ |
| CPU architecture | ✅ |
| Node.js version | ✅ |
| pnpm version | ✅ |
| Python version | ✅ |
| uv version | ✅ |
| Package manifests (committed) | ✅ |
| Lockfile hashes | ✅ |
| Optional dependency groups | ✅ |
| Platform markers | ✅ |
| Native build requirements | ✅ |
| Model-runtime version | ✅ |
| GPU-runtime details | When applicable |

### Reproducibility Levels

| Level | Label | Description |
|---|---|---|
| R0 | Unrecorded | Not acceptable for approved development |
| R1 | Manifest Recorded | Dependencies declared but not locked |
| R2 | Locked | Exact dependency graph committed |
| R3 | Environment Recreated | Fresh environment installs successfully from lockfile |
| R4 | Cross-Platform Verified | Fresh install succeeds on all supported OS |
| R5 | Offline Bundle Verified | Approved cached artifacts install without network |

**Target:** Development environments target R3 from Step 12. CI targets R3+.
Version 1.0 release work should target the highest practical verified level (R4 or R5).

---

## 6. Offline Installation Policy

Sovereign AI Studio is local-first, but normal development relies on online registries.
Offline preparation for release builds must be planned separately.

### Required Future Capabilities

| Capability | Phase |
|---|---|
| pnpm package cache inventory | Phase 18 |
| pnpm offline store (`pnpm fetch` bundle) | Phase 18 |
| Python wheel artifact cache (uv cache) | Phase 18 |
| Integrity hash verification | Phase 18 |
| License records for bundled artifacts | Phase 18 |
| Platform-specific offline bundle separation | Phase 18 |
| Optional runtime bundle separation | Phase 18 |
| Model-download separation from package install | Phase 5 |

### Offline Bundle Rules

- Offline bundles must not contain credentials.
- Offline bundles must not include unapproved packages.
- Packages must be traceable to approved manifests and lockfiles.
- Model files must not be treated as ordinary package dependencies.
- Offline bundles must be platform-specific where architecture or native code requires it.
- Offline installation must be tested from a clean environment without network access.

**No offline bundle is created in Step 11 or Step 12.**

---

## 7. Dependency Drift

A developer installation that has drifted from the committed lockfile is not an approved state.

Signs of dependency drift:
- `pnpm install` changes the lockfile without an explicit dependency modification.
- `uv sync` installs versions not recorded in `uv.lock`.
- A test passes locally but fails in CI due to version difference.

Resolution:
1. Regenerate the lockfile with the approved tool version.
2. Review the diff to understand what changed.
3. Update manifests if needed.
4. Commit the updated lockfile.
