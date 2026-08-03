# Dependency and Package Standards

> **Status:** Defined — Phase 2 Step 8
> **Version pinning policy:** Defined in Phase 2 Step 11

---

## 1. Adding a Dependency

A dependency may only be added with a written justification covering:

| Field | Description |
|---|---|
| Purpose | Why this library is needed |
| Alternatives | What was considered and why rejected |
| License | SPDX license identifier (compatible with project license) |
| Size | Approximate bundle/install size impact |
| Platform support | Windows, macOS, Linux compatibility |
| Security history | Known CVEs or concerning patterns |
| Update policy | How often it receives security updates |
| Removal impact | What breaks if we need to remove it later |

**Rejected reasons (not acceptable justifications):**
- "It's popular"
- "Everyone uses it"
- "It saves a few lines"

---

## 2. Core Rules

- Prefer Python standard library over third-party packages where reasonable
- Do not add two packages that solve the same problem
- Do not add a package to avoid writing 10 lines of straightforward code
- Provider SDKs must remain isolated behind adapters — never imported by domain code
- Optional runtimes (llama.cpp bindings, etc.) remain optional — graceful degradation when absent
- Production dependencies and development dependencies are declared separately

**Python dependency files:**
- `pyproject.toml` under `[project.dependencies]` — production dependencies
- `pyproject.toml` under `[project.optional-dependencies.dev]` — development only

**Node.js dependency files:**
- `package.json` `dependencies` — runtime dependencies
- `package.json` `devDependencies` — development only

---

## 3. Version Constraints

Version pinning policy is defined in Phase 2 Step 11. General guidance:

- Do not use `>=` without an upper bound in production dependencies
- Do not use `*` or `latest` for production dependencies
- Security-critical packages should be pinned or tightly constrained
- Test frameworks and linters may use wider ranges

---

## 4. Package Responsibility Rules

Every package must have:
- A clear, documented single responsibility
- An identified owner phase
- A defined public API (what it exports)
- No circular dependencies with other packages

**Packages must not become dumping grounds.** If a package accumulates unrelated utilities,
split it.

**Circular dependencies are forbidden:**
```
packages/contracts → must not import from packages/design-system
packages/design-system → must not import from packages/contracts
services/ → must not import from apps/
apps/ → must not import service internals
```

---

## 5. Security Requirements

Before adding any package:

- Search the package in PyPI / npm for recent security advisories
- Verify the package has active maintenance (last commit < 12 months)
- Verify the package is not a known typosquatting target
- For packages with native code (C extensions, N-API modules): verify source and build provenance

---

## 6. Removal Impact Analysis

When removing a package:

1. Identify all call sites in the codebase
2. Plan replacements or reimplementations
3. Update all dependency declarations
4. Update documentation
5. Run the full test suite
6. Record the removal in the changelog
