# Dependency Change Proposal Template

> **Authority:** [`AGENTS.md`](../../../../AGENTS.md)
> **Usage:** Copy and fill out for every dependency addition, upgrade, or removal.

---

```markdown
# Dependency Change Proposal — [PROPOSAL-ID]

## 1. Proposal Metadata

| Field | Value |
|---|---|
| Proposal ID | DEP-CHG-YYYY-NNN |
| Date | YYYY-MM-DD |
| Requester | (agent role / developer) |
| Owning package path | (e.g., apps/desktop, services/sovereign-backend) |
| Change type | Add / Upgrade / Remove |

## 2. Dependency Details

| Field | Value |
|---|---|
| Ecosystem | Node / Python |
| Package name | (exact name as published) |
| Requested version range | (e.g., ^3.0.0 or >=1.5.0,<2.0.0) |
| Dependency class | production / development / optional-feature / platform-specific / etc. |
| Optional group (if applicable) | (e.g., cuda, providers, test) |

## 3. Purpose

**What does this dependency enable?**

(Describe the capability or feature it provides.)

**Why is this the right package?**

(Explain why this specific package was selected.)

## 4. Existing Alternatives Considered

| Alternative | Reason rejected |
|---|---|
| Standard library | (Does not provide X because...) |
| Existing approved packages | (None provide X because...) |
| In-house implementation | (Would require N days and has risk Y because...) |

## 5. Impact Analysis

### Runtime Impact

(How does this affect application startup time, memory, and runtime behavior?)

### Build Impact

(Does this add native extensions? Build dependencies? CI build time?)

### Package Size Impact

(Approximate installed size. Large packages require justification.)

### Performance Impact

(Any known performance concerns with this package?)

## 6. Security Review

| Check | Result | Notes |
|---|---|---|
| Official registry source | ✅ / ❌ / TBD | |
| Publisher trusted | ✅ / ❌ / TBD | |
| Maintenance active | ✅ / ❌ / TBD | (last release date) |
| No known open CVEs | ✅ / ❌ / TBD | |
| Install scripts reviewed | ✅ / N/A | |
| Network behavior reviewed | ✅ / ❌ / TBD | |
| Filesystem behavior reviewed | ✅ / ❌ / TBD | |
| Transitive deps reviewed | ✅ / ❌ / TBD | (count: N) |
| High-risk category | Yes / No | (specify if yes) |

## 7. License Review

| Field | Value |
|---|---|
| License identifier | (SPDX identifier) |
| License source | package metadata / source file |
| Notice required | Yes / No |
| Redistribution restrictions | (none / describe) |
| Additional review required | Yes / No |
| Review status | Approved / Pending / Escalated |

## 8. Provenance

| Field | Value |
|---|---|
| Registry | npm / PyPI |
| Package URL | (URL to package listing) |
| First-adoption integrity check | Pending (to be verified during installation) |

## 9. Native Code

| Field | Value |
|---|---|
| Uses native extensions | Yes / No |
| Native language | (Rust / C / C++ / N/A) |
| Prebuilt wheels available | Yes / No / Partial |
| Source-build required | Yes / No / Optional |
| Platform matrix | Windows / macOS / Linux / Subset |

## 10. Install Scripts

| Field | Value |
|---|---|
| Declares install scripts | Yes / No |
| Script content reviewed | Yes / N/A |
| Scripts accepted | Yes / No |

## 11. Platform Support

| Platform | Supported | Notes |
|---|---|---|
| Windows (x64) | ✅ / ❌ / TBD | |
| macOS (Intel) | ✅ / ❌ / TBD | |
| macOS (Apple Silicon) | ✅ / ❌ / TBD | |
| Linux (x64) | ✅ / ❌ / TBD | |

**Platform markers needed:** Yes / No

## 12. Offline Install Impact

(Does this package have large artifacts? Will it complicate offline bundles?)

## 13. Transitive Dependency Impact

| Metric | Value |
|---|---|
| New transitive dependencies | N |
| Any high-risk transitive packages | Yes / No |
| Lockfile churn expected | Small / Medium / Large |

## 14. Testing Plan

(What tests will verify correct behavior of this dependency?)

## 15. Rollback Plan

(How will this dependency be removed if it causes problems?)

## 16. Removal Plan

(When is this dependency expected to be removed or replaced, if ever?)

## 17. Approval Status

| Role | Status | Date |
|---|---|---|
| Requester | Proposed | YYYY-MM-DD |
| Reviewer | Approved / Changes required | YYYY-MM-DD |
| Project owner | Approved / Pending | YYYY-MM-DD |
```
