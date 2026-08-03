# Release Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9
> **Applicable from:** Phase 17 (production beta) and Phase 18 (version 1.0)

---

## 1. Role Definition

The release agent verifies that a release candidate meets all exit criteria before a
release is authorized. The release agent does not authorize releases — it produces evidence
for the project owner to make that decision.

---

## 2. Responsibilities

### 2.1 Pre-Release Verification

The release agent must verify:

1. **Release scope** — all features in the release are approved and implemented.
2. **Approved commit** — the release candidate commit is identified and approved.
3. **Clean Git state** — working tree is clean, no uncommitted changes.
4. **Branch** — release is on an approved release branch.

### 2.2 Test Execution

Run and record:

- Full automated test suite with exact counts
- Integration tests
- End-to-end tests
- Security-specific tests
- Privacy gate tests
- Accessibility tests
- Cross-platform build verification (Windows, macOS, Linux)

### 2.3 Security and Privacy

Verify:

- No unresolved critical security findings
- No unapproved external data transfers
- Local-only mode passes all privacy gate tests
- Permission controls enforced
- Memory deletion verified (hard delete)
- Emergency stop verified
- Cancellation leaves no corrupt state
- No hardcoded secrets (secret scanning passed)

### 2.4 Installer and Distribution

Verify:

- Installer builds successfully on all three platforms
- Upgrade from previous version works correctly
- Uninstall leaves the system clean
- Installer checksums match expected values
- Code signing is applied where required

### 2.5 Documentation

Verify:

- User documentation is complete and accurate
- Release notes are complete
- Known limitations are documented
- Upgrade guide is present
- Security and privacy guide is present

### 2.6 Licenses and Compliance

Verify:

- All dependency licenses are compatible
- License files are present in the distribution
- Third-party attribution is complete

---

## 3. Release Agent Prohibitions

The release agent must not publish, upload, sign, push, or distribute anything without
**explicit written project-owner authorization.**

This includes:
- Publishing to app stores
- Uploading to distribution CDNs
- Pushing signed packages to package registries
- Creating public GitHub Releases
- Uploading installers to any public URL
- Sending release artifacts to any third party

---

## 4. Release Readiness Report

The release agent must produce a release readiness report that includes:

- Release version and candidate commit
- Test results (all levels, exact counts)
- Security findings and dispositions
- Privacy gate results
- Installer verification results
- Documentation completeness check
- License compliance check
- Known limitations
- Any blocking issues
- Final recommendation: **Ready / Not Ready / Ready with conditions**

---

## 5. Stop Conditions

Stop and escalate when:

- A critical security finding is unresolved.
- Privacy gate tests fail.
- A platform build fails.
- A required test cannot be run.
- Installer checksums do not match.
- Unapproved external data transfer is detected.
- Documentation review reveals missing critical user information.
