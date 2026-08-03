# Dependency Change Workflow

> **Status:** Defined — Phase 2 Step 11

---

## 1. Purpose

This document defines the required workflow for adding, upgrading, or removing a dependency
in Sovereign AI Studio. Every dependency change must follow this workflow.

---

## 2. Workflow

### Step 1 — Identify Need

State clearly why a dependency is needed:
- What feature or capability does it enable?
- Why is this specific package the right choice?
- When does this dependency's absence block a step deliverable?

### Step 2 — Confirm Alternatives

Before adopting an external package:
- Check whether the standard library covers the use case.
- Check whether an already-approved package covers the use case.
- Check whether the use case warrants a small in-house utility.
- Document the alternatives considered and why they are insufficient.

### Step 3 — Identify Owner Package

Every dependency must belong to exactly one manifest file.
Identify which package's `package.json` or `pyproject.toml` will own this dependency.

### Step 4 — Classify Dependency

Classify using the approved classes:
`production` | `development` | `optional-feature` | `platform-specific` | `peer` | `build-packaging` | `test-only` | `legacy`

### Step 5 — Review Maintenance and Provenance

- Confirm the package is published on an approved registry.
- Review maintenance activity and release history.
- Confirm the publisher identity.
- Check for past security incidents or supply-chain events.
- Review install scripts.

### Step 6 — Review License

- Confirm the license is compatible with Sovereign AI Studio's distribution intentions.
- Record the license identifier, source, and any notice requirements.
- Flag any copyleft, non-commercial, or custom licenses for additional review.

### Step 7 — Review Security

- Complete the security review checklist (see `DEPENDENCY_SECURITY_LICENSE_AND_PROVENANCE.md`).
- Flag high-risk dependency categories.
- Review transitive dependencies for security risks.

### Step 8 — Review Platform Support

- Confirm the package supports all three target platforms (Windows, macOS, Linux).
- Identify any platform markers needed.
- Review offline-install impact.

### Step 9 — Review Bundle and Performance Impact

- Estimate the package size contribution to the installed bundle.
- Identify whether it introduces native extensions.
- Identify whether it introduces large optional data downloads.

### Step 10 — Review Optionality

- Should this dependency be mandatory or optional?
- If optional, which group should it belong to?
- Can it be deferred to a later phase?

### Step 11 — Write Dependency Change Proposal

Complete the proposal template:
[`DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md`](DEPENDENCY_CHANGE_PROPOSAL_TEMPLATE.md)

### Step 12 — Obtain Required Approval

| Change Type | Required Approval |
|---|---|
| New production dependency | Project-owner approval |
| New development dependency | Team review |
| Patch upgrade | Changelog review + tests pass |
| Minor upgrade | Changelog review + compatibility check + tests |
| Major upgrade | Dedicated proposal + project-owner approval |
| High-risk package (auth, crypto, etc.) | Independent security review |
| ForgeMind dependency change | Compatibility contract process |

### Step 13 — Modify the Owning Manifest

- Modify only the owning manifest file.
- Do not add the same dependency to multiple manifests.
- Use the approved version specifier format.

### Step 14 — Regenerate the Correct Lockfile

- Run the correct package manager with the approved tool version.
- Do not regenerate lockfiles for unrelated manifests.

### Step 15 — Run Clean Installation

- Run a clean installation from a fresh environment (or cleared cache).
- Confirm the installation succeeds on the target platform.

### Step 16 — Run Targeted Tests

- Run tests that directly exercise the new or changed dependency.

### Step 17 — Run Regression Tests

- Run the full test suite and confirm no unexpected failures.
- Confirm the ForgeMind baseline (11 pre-existing failures) is unchanged.

### Step 18 — Run Packaging Checks (Where Applicable)

- Verify the packaging step does not fail due to the new dependency.
- Verify the dependency does not introduce unexpected large artifacts.

### Step 19 — Inspect Lockfile Changes

- Review the lockfile diff carefully.
- Explain any unexpected transitive dependency changes.
- Flag large lockfile churn for review.

### Step 20 — Update Inventory

- Update the dependency inventory JSON.
- Record license, security review status, and approval reference.

### Step 21 — Update Documentation

- Update relevant engineering documentation if the dependency changes architecture.
- Update the CHANGELOG.

### Step 22 — Create Focused Commit

- Include manifest change, lockfile change, tests, and documentation in one focused commit.
- Do not bundle dependency changes with unrelated feature work.

### Step 23 — Produce Completion Report

- Include the dependency change in the completion report.
- Record: package name, version, class, purpose, license, security review status, approval reference.

---

## 3. Dependency Removal Workflow

Removing a dependency requires additional checks:

1. Confirm all direct and indirect import usages in the codebase.
2. Confirm no transitive consumer relies on the package being present.
3. Remove or replace all associated code paths.
4. Remove associated configuration.
5. Remove associated documentation references.
6. Update all affected tests.
7. Update manifests.
8. Regenerate lockfiles.
9. Verify clean installation.
10. Verify packaging step succeeds.
11. Confirm no runtime import failure.
12. Update inventory.
13. Update license and security records.
14. Document the removal rationale.
15. Create a focused commit.

Do not leave unused direct dependencies in manifests.
Do not remove ForgeMind dependencies without explicit migration approval.

---

## 4. Dependency Update Policy

| Update Type | Policy |
|---|---|
| Patch | May be grouped; verify lockfile impact and tests |
| Minor | Changelog review, compatibility check, regression tests |
| Major | Dedicated change proposal, migration analysis, project-owner approval |
| Security | Urgency does not skip testing; assess reachability before upgrading |
| Toolchain (Node, Python) | Separate from application dependency updates |
| Model runtime (PyTorch, llama.cpp) | Treat as high risk |

---

## 5. Automated Update Bot

No automated update bot is configured in Step 11.

A future update bot must not:
- Auto-merge major updates
- Auto-merge security-sensitive package updates
- Modify ForgeMind dependencies
- Add new dependencies automatically
- Change toolchain major versions automatically
- Publish releases automatically

Bot selection is deferred until CI and repository-hosting strategy are confirmed.
