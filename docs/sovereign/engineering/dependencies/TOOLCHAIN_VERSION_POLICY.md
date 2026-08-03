# Toolchain Version Policy

> **Status:** Defined — Phase 2 Step 11
> **Implementation:** Exact versions selected and declared in Phase 2 Step 12

---

## 1. Purpose

This document defines how toolchain versions — Node.js, pnpm, Python, uv, and Git — are
selected, recorded, updated, and enforced across Sovereign AI Studio development.

---

## 2. Node.js

**Policy:** Use one active supported LTS release line.

Rules:
- Record one exact approved patch version for reproducible local development and CI.
- Do not rely on a developer's unrecorded system Node version.
- Do not use an unsupported (end-of-life) Node line.
- Do not use a non-LTS current release for production development.
- Update the patch version through a reviewed toolchain change (not silently).

**Future version declaration:** `.node-version` file or equivalent cross-platform mechanism.
The exact format is selected and implemented in Phase 2 Step 12.

**Exact version:** Not yet selected. Recorded as `DEP-OQ-001` in the open questions register.
Selection must consider: current Node LTS schedule, Electron compatibility, pnpm compatibility.

---

## 3. pnpm

**Policy:** Use one exact pnpm version. Activate through Corepack where supported.

Rules:
- Record the approved pnpm version in the root `package.json` `packageManager` field.
- All team members and CI must use the same pnpm version.
- Lockfile changes must be generated using the approved pnpm version.
- Upgrading pnpm requires a separate toolchain change with lockfile regeneration.
- Do not permit arbitrary developer-selected pnpm versions.

**Exact version:** Not yet selected. Recorded as `DEP-OQ-003`.
Selection must consider: current pnpm stable release, Corepack support, workspace feature stability.

---

## 4. Python (CPython)

**Policy:** Define a supported CPython range. Record one preferred exact patch version.

Rules:
- Minimum version is `>=3.10` (inherited from ForgeMind's `pyproject.toml requires-python`).
- Record one exact preferred patch for local development and CI reproducibility.
- Do not claim compatibility with Python versions not tested.
- Legacy ForgeMind Python version requirements are separately documented and unchanged.
- Do not silently assume the developer's system Python satisfies the requirement.

**Future version declaration:** `.python-version` file managed by `uv` or equivalent.
The exact declaration format is implemented in Phase 2 Step 12.

**Exact preferred version:** Not yet selected. Recorded as `DEP-OQ-002`.
Selection must consider: current CPython supported releases, PyTorch compatibility, torch
platform wheels availability, uv compatibility.

---

## 5. uv

**Policy:** Use one approved uv version for lockfile generation.

Rules:
- Record the uv version used to generate the lockfile.
- Review uv upgrades separately from application dependency upgrades where practical.
- A uv upgrade that changes lockfile format requires regenerating the lockfile and reviewing the diff.
- CI must use the same uv version as local development.

**Exact version:** Not yet selected. Recorded as `DEP-OQ-004`.
Selection must consider: current uv stable release, uv.lock format stability, pyproject.toml workspace support.

---

## 6. Git

**Policy:** Document a minimum supported Git capability level.

Required Git capabilities for standard workflow:
- `git status`, `git log`, `git diff`, `git add`, `git commit`, `git checkout`, `git branch`
- `git check-ignore` for `.gitignore` validation
- `git stash` (optional, for developer convenience)
- Submodule support is not required

**Minimum version:** A specific version is not claimed without testing evidence.
Practically, Git 2.28+ is expected on developer machines and CI.
Windows Git for Windows and macOS Homebrew/Xcode Git are the primary supported distributions.

---

## 7. Platform Build Toolchains

Future release builds may require platform-specific toolchain components:

| Platform | Required Tools | Phase |
|---|---|---|
| Windows | Windows Build Tools (MSVC or equivalent for native Node extensions) | Phase 18 |
| macOS | Xcode Command Line Tools | Phase 18 |
| Linux | GCC or Clang, make, standard library headers | Phase 18 |

These are isolated from normal runtime dependencies and are documented separately in:
[`OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md`](OPTIONAL_PLATFORM_AND_HARDWARE_DEPENDENCIES.md)

---

## 8. Toolchain Update Process

Toolchain updates follow a stricter process than ordinary dependency updates:

1. Identify the new version and its release notes.
2. Check compatibility with all package manifests and locked dependencies.
3. Check Electron and Chromium Node version requirements (for Node updates).
4. Check torch and other native libraries (for Python updates).
5. Update the version declaration file.
6. Regenerate affected lockfiles with the new toolchain version.
7. Run the full test suite.
8. Run clean installation from a fresh environment.
9. Document the update in the dependency change workflow.
10. Create a focused commit.

Toolchain updates must not be bundled with application dependency changes.

---

## 9. Version Enforcement

Toolchain version enforcement at Step 11 is documented but not automated.

Future enforcement mechanisms (Phase 2 Step 12+):
- Corepack prevents using an unapproved pnpm version when running Node commands.
- `uv` version may be enforced in CI through pinned tool installation.
- CI pipelines will declare exact toolchain versions in their configuration.
- Developer setup scripts (Step 12) will document the required tool versions.
