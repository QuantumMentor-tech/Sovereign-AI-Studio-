# Review Report Template

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9
> **Usage:** Copy and fill out for every independent review.

---

```markdown
# Review Report — Phase <N> Step <N>: <Step Name>

## 1. Review Scope

**Reviewed step:** Phase <N> Step <N>: <step name>
**Reviewed commit:** <hash>
**Reviewer role:** Independent Reviewer / UI/UX Reviewer / Security Reviewer
**Review date:** <date>
**Implementer completion report reviewed:** Yes / No

## 2. Reviewed Files

| File | Change Type |
|---|---|
| <path> | Created / Modified / Deleted |

## 3. Step Acceptance Criteria

| Criterion | Met | Evidence |
|---|---|---|
| <criterion 1> | ✅ / ❌ | <evidence> |
| <criterion 2> | ✅ / ❌ | <evidence> |

## 4. Test Reproduction

**Command:** `python -m pytest -p no:cacheprovider --tb=no -q`

| Metric | Implementer Reported | Reviewer Observed | Match |
|---|---|---|---|
| Collected | <N> | <N> | ✅ / ❌ |
| Passed | <N> | <N> | ✅ / ❌ |
| Failed | <N> | <N> | ✅ / ❌ |
| Skipped | <N> | <N> | ✅ / ❌ |

**Discrepancies:** None / <description>

## 5. Critical Findings

> Critical findings block release immediately.

| ID | Location | Description | Recommendation |
|---|---|---|---|
| CR-001 | <path:line> | <description> | <recommendation> |

_None found / See above_

## 6. High Findings

> High findings should be fixed before merge.

| ID | Location | Description | Recommendation |
|---|---|---|---|
| HI-001 | <path:line> | <description> | <recommendation> |

_None found / See above_

## 7. Medium Findings

| ID | Location | Description | Recommendation |
|---|---|---|---|
| MD-001 | <path:line> | <description> | <recommendation> |

_None found / See above_

## 8. Low Findings

| ID | Location | Description | Recommendation |
|---|---|---|---|
| LW-001 | <path:line> | <description> | <recommendation> |

_None found / See above_

## 9. Informational Findings

| ID | Observation |
|---|---|
| IN-001 | <observation> |

_None / See above_

## 10. Architecture Review

| Check | Result | Notes |
|---|---|---|
| Process boundaries respected | ✅ / ❌ | |
| Dependency direction correct | ✅ / ❌ | |
| Renderer isolation preserved | ✅ / ❌ | |
| Loopback binding preserved | ✅ / ❌ | |
| Adapter pattern respected | ✅ / ❌ | |
| No ForgeMind direct imports | ✅ / ❌ | |
| No circular dependencies | ✅ / ❌ | |

## 11. Security Review

| Check | Result | Notes |
|---|---|---|
| No secrets in staged files | ✅ / ❌ | |
| No shell=True without justification | ✅ / ❌ | |
| No string-built SQL | ✅ / ❌ | |
| torch.load uses weights_only=True | ✅ / N/A | |
| Input validation at trust boundaries | ✅ / N/A | |
| No unapproved external calls | ✅ / ❌ | |

## 12. Privacy Review

| Check | Result | Notes |
|---|---|---|
| No private user data in tests | ✅ / ❌ | |
| No silent telemetry introduced | ✅ / ❌ | |
| Local-only mode preserved | ✅ / N/A | |
| Conversation data not routed to training | ✅ / N/A | |

## 13. UI/UX Review

| Check | Result | Notes |
|---|---|---|
| Dark theme complete | ✅ / N/A | |
| Keyboard navigation | ✅ / N/A | |
| Focus indicators visible | ✅ / N/A | |
| WCAG 2.2 AA contrast | ✅ / N/A | |
| All interaction states present | ✅ / N/A | |
| Before/after screenshots present | ✅ / N/A | |

## 14. Compatibility Review

| Check | Result | Notes |
|---|---|---|
| ForgeMind CLI unchanged | ✅ / ❌ | |
| ForgeMind source unchanged | ✅ / ❌ | |
| Tokenizer format unchanged | ✅ / N/A | |
| Checkpoint format unchanged | ✅ / N/A | |
| Config schema unchanged | ✅ / N/A | |

## 15. Test Quality Review

| Check | Result | Notes |
|---|---|---|
| New behavior has tests | ✅ / N/A | |
| Failure paths tested | ✅ / N/A | |
| No tests deleted | ✅ / ❌ | |
| No tests weakened | ✅ / ❌ | |
| No skips added to pass | ✅ / ❌ | |

## 16. Documentation Review

| Check | Result | Notes |
|---|---|---|
| Documentation matches implementation | ✅ / ❌ | |
| No future features described as current | ✅ / ❌ | |
| All links valid | ✅ / ❌ | |
| JSON files valid | ✅ / ❌ | |
| No secrets in documentation | ✅ / ❌ | |

## 17. Rollback Review

| Check | Result | Notes |
|---|---|---|
| Rollback instructions present | ✅ / ❌ | |
| Rollback is non-destructive | ✅ / ❌ | |
| Artifacts preserved | ✅ / N/A | |

## 18. Scope Creep Review

| Check | Result | Notes |
|---|---|---|
| No unrelated changes | ✅ / ❌ | |
| No next-step work included | ✅ / ❌ | |
| No hidden dependency changes | ✅ / ❌ | |
| Only approved files changed | ✅ / ❌ | |

## 19. Recommendation

**Approval status:** Approved / Approved with conditions / Changes required / Rejected

**Conditions (if any):**
<list conditions that must be met>

**Fixes not performed during this read-only review:**
<list any fixes the reviewer identified but did not implement>

**Reviewer note:**
<brief summary of the review outcome>
```
