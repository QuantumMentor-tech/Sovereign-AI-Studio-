# Node and Desktop Dependency Policy

> **Status:** Defined — Phase 2 Step 11
> **Implementation:** Package manifests created in Phase 2 Step 12 and later phases

---

## 1. Purpose

This document defines how Node.js and desktop (Electron, React, TypeScript, Vite) dependencies
are declared, versioned, maintained, and governed in Sovereign AI Studio.

---

## 2. Package Manager

**Approved:** pnpm
**Workspace strategy:** pnpm workspaces
**Activation:** Corepack via `packageManager` field in root `package.json`

No Node package manager or manifest exists in Step 11. Configuration begins in Step 12.

---

## 3. Version Specifier Rules

### Application Packages

For production and development packages in application manifests:
- Use reviewed compatible ranges (e.g., `^1.2.3` where appropriate).
- Commit the exact resolved dependency graph in `pnpm-lock.yaml`.
- Avoid unnecessarily broad ranges.
- **Do not use:** `*`, `latest`, undocumented distribution tags.
- **Avoid:** broad major-version ranges (e.g., `>=1.0.0 <10.0.0`) without justification.

### Security-Sensitive Packages

For packages controlling Electron security, IPC, authentication, secret handling, packaging,
code signing, auto-updates, or database migrations:
- Use tighter reviewed ranges.
- Major updates require a dedicated review and approval.
- Changes to these packages must be explicitly called out in the change proposal.

### Internal Workspace Packages

Internal packages reference each other using the workspace protocol:
- `workspace:*` (or an approved stricter form — confirmed in Step 12)
- The exact convention must be consistent across the entire repository.
- Do not use relative path references (`../`) for workspace packages in production manifests.

---

## 4. Pre-Release Version Policy

Do not use alpha, beta, release-candidate, nightly, or canary dependency versions in production
manifests without:
- Written justification in a dependency change proposal
- Explicit project-owner approval
- An isolation strategy (separate optional group or feature-flagged code path)
- A clear plan to migrate to a stable release

---

## 5. Git Dependency Policy

Git URL dependencies are **prohibited by default** as production package sources.

A Git dependency may only be used when:
1. A written justification is provided (why no published package is sufficient)
2. The reference uses an immutable commit SHA (not a branch name or tag)
3. Provenance review is completed
4. License review is completed
5. Security review is completed
6. A removal plan is documented

Git dependencies must be flagged in every review and tracked as technical debt.

---

## 6. Local Path Dependency Policy

Local path dependencies (`file:../path`) are allowed **only for owned workspace packages**.

Prohibited:
- Dependencies on untracked machine-local directories
- Dependencies on paths outside the repository root
- Dependencies on system-installed packages via local paths

---

## 7. Direct URL Dependency Policy

Direct URL dependencies are prohibited by default. Same restrictions as Git dependencies.

---

## 8. Package Ownership

Every Node dependency must have an identified owner:

| Package Location | Dependency Owner |
|---|---|
| `package.json` (root) | Engineering / tooling — shared workspace scripts and Corepack |
| `apps/desktop/package.json` | Desktop application team (Phase 3+) |
| `packages/contracts/package.json` | Contracts package (Phase 3+) |
| `packages/design-system/package.json` | Design system (Phase 3+) |
| `packages/agent-manifests/package.json` | Agent framework (Phase 6+) |
| `packages/tool-manifests/package.json` | Tool runtime (Phase 7+) |
| `packages/shared-config/package.json` | Engineering / tooling (Step 12) |

A dependency must not be added to a manifest it does not own.
A dependency shared between packages must live in the lowest common owner manifest.

---

## 9. Dependency Classes (Node)

| Class | Description | Location |
|---|---|---|
| `dependencies` | Required at runtime by the packaged application | `apps/desktop/package.json`, `packages/*/package.json` |
| `devDependencies` | Required only during development, testing, or build | Any manifest |
| `peerDependencies` | Declares compatibility requirement with host; used sparingly | `packages/*/package.json` |

---

## 10. Native Extensions

Node packages with native C/C++ extensions require:
- Supported platform matrix documented
- Wheel/prebuilt binary availability reviewed
- Source-build fallback analyzed
- Installer impact assessed
- Offline-install impact assessed
- Security review (install scripts, network behavior)
- Uninstall and cleanup behavior documented

---

## 11. Planned Desktop Package Groups (Illustrative — Not Implemented)

These groups are illustrative of the intended future dependency structure. No packages are approved or installed in Step 11.

**Future production dependencies (desktop):**
- Electron runtime
- React and React DOM
- TypeScript
- Monaco Editor

**Future development dependencies:**
- Vite and Electron Vite
- TypeScript compiler
- ESLint and Prettier
- Vitest and React Testing Library
- Playwright for E2E testing
- Electron Forge or Electron Builder for packaging

**All packages require formal dependency change proposals before being added.**

---

## 12. Renderer Security Rules

When adding packages used in the Electron renderer:
- Do not add packages that attempt to access the Node.js environment directly.
- Do not add packages that use `eval()`, `new Function()`, or dynamic code execution.
- Do not add packages that make outbound HTTP requests from the renderer process.
- Review Content Security Policy compatibility for every new renderer package.
