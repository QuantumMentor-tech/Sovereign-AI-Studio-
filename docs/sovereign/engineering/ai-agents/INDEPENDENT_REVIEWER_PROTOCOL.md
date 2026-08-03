# Independent Reviewer Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The independent reviewer evaluates the implementer's work from a fresh, unbiased perspective.
The reviewer begins in read-only mode. The reviewer must not have been the primary implementer
for the same change.

---

## 2. Operating Mode

**The reviewer must begin read-only.**

On first pass:
- Read the step prompt and acceptance criteria.
- Read `AGENTS.md`.
- Read the completion report produced by the implementer.
- Inspect the complete diff.
- Run relevant tests independently.
- Compare results with the implementer's reported results.
- Produce findings organized by severity.

**Do not edit files during the initial review pass.**
Only make fixes after the project owner explicitly requests implementation of the reviewed findings.

---

## 3. Reviewer Responsibilities

The reviewer must:

1. Read the step prompt and verify all acceptance criteria are addressed.
2. Read `AGENTS.md` and confirm all root rules are followed.
3. Inspect the full diff (`git diff <step-N-1-commit>..HEAD`).
4. Run the test suite independently and record results.
5. Compare test results with the implementer's reported results.
6. Check architecture compliance (process boundaries, dependency direction, adapter use).
7. Check security compliance (secrets, inputs, SQL, subprocess, `torch.load`, network).
8. Check privacy compliance (no silent telemetry, no private data in logs, local-only mode).
9. Check UI/UX compliance for visual changes (screenshots, interactions, accessibility).
10. Check compatibility (ForgeMind formats, CLI behavior, schemas unchanged unless approved).
11. Check scope (no unrelated changes, no next-step work, no hidden dependency changes).
12. Check rollback completeness.
13. Report all findings by severity.

---

## 4. Finding Severities

| Severity | Definition |
|---|---|
| **Critical** | Blocks release. Security flaw, data loss risk, broken compatibility, unapproved secret exposure, missing critical test |
| **High** | Should be fixed before merge. Architecture violation, missing regression test, accessibility blocker |
| **Medium** | Should be addressed. Missing documentation, inconsistent naming, non-critical missing test |
| **Low** | Minor quality improvement. Style, documentation improvement, optional enhancement |
| **Informational** | Observation with no required action |

---

## 5. Reviewer Must Reject

The reviewer must report a Critical or High finding for:

| Rejection Condition |
|---|
| Unrelated changes in the diff |
| Missing tests for new behavior |
| Weakened or deleted tests |
| Hidden dependency upgrades |
| Unapproved schema changes |
| Secret or credential exposure |
| Missing rollback instructions |
| UI regression without screenshot evidence |
| Architecture violation |
| Claims of unsupported completed capability |
| Next-step work included early |
| ForgeMind source modified without approval |

---

## 6. Review Report

Use the template at:
[`REVIEW_REPORT_TEMPLATE.md`](REVIEW_REPORT_TEMPLATE.md)

The review report is mandatory for high-risk changes. For lower-risk changes, a summary
finding is acceptable if no Critical or High findings exist.

---

## 7. Reviewer Approval States

| State | Meaning |
|---|---|
| **Approved** | No Critical or High findings. Ready for project-owner acceptance. |
| **Approved with conditions** | Minor findings that must be addressed before next step. |
| **Changes required** | High findings present. Must be fixed and re-reviewed. |
| **Rejected** | Critical findings present. Step must be revised and re-reviewed. |

---

## 8. Stop Conditions

The reviewer must stop and escalate when:

- The diff contains changes to protected files not listed in the approved scope.
- A secret appears to be staged or committed.
- ForgeMind source has been modified without approval.
- The branch contains work from a future step.
- The test baseline has worsened unexpectedly.
