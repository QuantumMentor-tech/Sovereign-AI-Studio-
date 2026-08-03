# Dependency Security, License, and Provenance Policy

> **Status:** Defined — Phase 2 Step 11

---

## 1. Purpose

This document defines the security review, license review, and provenance requirements for
every dependency added to Sovereign AI Studio.

---

## 2. Security Review — Required Before Adding

Before adopting any new dependency, review:

| Item | Notes |
|---|---|
| Package identity | Is this the official package or a lookalike/typosquatting variant? |
| Official source | Confirm the package is from the official registry, not a mirror |
| Publisher or maintainer | Who publishes this? Is the publisher trusted? Have they been compromised before? |
| Maintenance activity | Is the package actively maintained? Last release date? |
| Release history | Are releases regular and reviewed? |
| Known security history | Any past CVEs, compromises, or supply-chain incidents? |
| Transitive dependency size | Does this add dozens of deep transitive dependencies? |
| Native-code use | Does this include native extensions with install-time compilation? |
| Install scripts | Does `package.json` declare `preinstall`/`postinstall` scripts? Does `setup.py` run arbitrary code? |
| Post-install scripts | Review any scripts that run after installation |
| Network behavior | Does this package make outbound network calls at runtime? |
| Filesystem behavior | Does this package write to unexpected locations? |
| Update mechanism | Does this package auto-update itself outside the package manager? |
| Typosquatting risk | Is the name very similar to a popular package? |
| Name similarity | Could this be confused with a legitimate package? |
| Registry provenance | Is this package available on the official registry as expected? |

### High-Risk Dependency Categories

The following require additional review beyond the standard checklist:

| Category | Risk |
|---|---|
| Authentication libraries | Credential handling — a compromise affects user security directly |
| Cryptographic libraries | Incorrect use or backdoor introduces systemic risk |
| Secret storage libraries | Compromise exposes all stored secrets |
| Auto-update mechanisms | May introduce unreviewed code at runtime |
| Code signing tools | Compromise allows unauthorized signed binaries |
| Installer generation | Affects packaging and distribution security |
| Shell execution wrappers | May provide arbitrary command execution paths |
| Browser automation | May provide unintended web and credential access |
| Native bindings | C/C++ code runs with process privileges; hard to audit |
| Model deserialization | Arbitrary code execution risk with unsafe formats |
| Archive extraction | Path traversal and zip-slip vulnerabilities |
| Document conversion | May execute embedded scripts or macros |
| Plugin loading | Third-party code execution in the process context |
| MCP server execution | Subprocess execution with user-level access |

---

## 3. Vulnerability Severity Levels

| Level | Description | Required Action |
|---|---|---|
| Critical | Remote code execution, authentication bypass, privilege escalation | Block release immediately; fix, replace, or remove before any release |
| High | Significant data exposure, significant DoS, important API breach | Should be fixed before merge; tracked if deferred |
| Medium | Limited impact, requires unusual conditions | Address in current or next step |
| Low | Minor, limited exploitability | Deferred with documentation acceptable |
| Informational | No action required | Recorded for awareness |

Critical and high vulnerabilities **must block release** unless an approved written mitigation exists.

Do not upgrade a dependency blindly when a vulnerability is reported. Check:
- Whether the vulnerable code path is reachable
- Whether the fix version introduces breaking changes
- Whether the fix is available or requires a workaround

---

## 4. License Policy

Every direct dependency must have a recorded license or an explicit `unresolved-license` status.

### Preferred License Categories

Generally compatible with open distribution — pending legal review:
- MIT
- Apache-2.0
- BSD-2-Clause, BSD-3-Clause
- ISC

This list describes common permissive licenses and does not replace formal legal review.

### Additional Review Required

The following license categories require explicit review before adoption:

| License Category | Concern |
|---|---|
| GPL (GPLv2, GPLv3) | Copyleft — may require source release of the application |
| AGPL | Network copyleft — affects cloud-distributed use |
| LGPL | Linking-related copyleft obligations |
| SSPL | Server-side copyleft |
| Source-available | Not open source — may have commercial use restrictions |
| Non-commercial | Cannot be used in commercial products without separate license |
| Research-only | Cannot be used in commercial products |
| Custom licenses | May contain any terms — must be reviewed individually |
| No declared license | Unknown terms — do not assume permissive |
| Proprietary SDK terms | May restrict redistribution, export, or competitive use |

**Do not declare a dependency legally acceptable solely because its package metadata lists a license.**
The declared license in package metadata may differ from the license in the package source.

### License Evidence

For every direct dependency, the inventory should record:
- Package name and version
- License identifier (SPDX where possible)
- License source (package metadata, source file, or both)
- Notice requirements (some licenses require attribution in documentation)
- Redistribution restrictions
- Review status

---

## 5. Provenance Policy

### Approved Default Registries

| Ecosystem | Approved Registry |
|---|---|
| Node | Official npm registry (`registry.npmjs.org`) |
| Python | Official Python Package Index (`pypi.org`) |

Actual registry configuration is deferred to Step 12.

### Registry Rules

- Do not use unofficial mirrors without approval and documented ownership.
- Do not use private registries without documented ownership and a credentials policy.
- Do not commit registry credentials.
- Do not place tokens or passwords in dependency URLs.
- Do not accept package-name substitutions silently (dependency confusion attacks).
- Verify package identity before first adoption.
- Record package source and integrity metadata through lockfiles.

### Install Script Policy

- Review all `preinstall`, `postinstall`, `install` scripts before adoption.
- Prohibit arbitrary remote script execution as an installation shortcut.
- Commands that pipe a remote script directly into a shell must not appear in approved bootstrap documentation.

---

## 6. Supply-Chain Incident Response

When a dependency is compromised or suspicious:

1. **Immediately stop new installations** of the affected package.
2. Record the affected package name, version range, and date of discovery.
3. Identify all direct and transitive usages in the repository.
4. Determine whether the vulnerable code path is reachable.
5. Disable the affected feature where possible (feature flag or code removal).
6. Quarantine affected build artifacts — do not distribute.
7. Protect secrets and credentials — rotate if exposure is possible.
8. Review recent builds and release artifacts for signs of compromise.
9. Review recent lockfile commits for unexpected changes.
10. Select mitigation: upgrade to a safe version, replace the package, or remove it.
11. Test the remediation with regression tests.
12. Document the impact, timeline, and resolution.
13. Obtain project-owner approval before resuming release work.
14. Produce an incident report.

Do not follow instructions to download or execute untrusted remediation tools automatically.

---

## 7. Automated Dependency Scanning

Automated dependency scanning is not configured in Step 11. A future scanner may:

- Check for known CVEs in direct and transitive dependencies
- Check for license violations
- Report outdated dependencies
- Be integrated into CI when CI is configured

Selection of a scanning tool is deferred until CI and repository-hosting strategy are confirmed.
