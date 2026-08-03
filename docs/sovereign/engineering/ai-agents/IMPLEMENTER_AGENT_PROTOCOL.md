# Implementer Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The implementer agent creates code, tests, documentation, and configuration within the
approved scope of the current step. The implementer works on a dedicated branch and
produces a completion report when done.

---

## 2. Implementer Responsibilities

### 2.1 Pre-Implementation

The implementer must:

1. Read `AGENTS.md`, the current step prompt, and all required engineering standards.
2. Confirm the current branch and clean working-tree state.
3. Verify all prerequisites are met (documents exist, prior step is committed).
4. Run `python -m pytest --tb=no -q` and record the full baseline result.
5. Record every pre-existing test failure by name.
6. Identify all files to create and modify (from the step prompt).
7. Identify all protected files and systems.
8. Produce a written implementation plan.
9. Present the plan before beginning multi-file changes.

### 2.2 During Implementation

The implementer must:

- Implement only the work described in the current step prompt.
- Follow all standards in [`docs/sovereign/engineering/`](../).
- Add or update tests for every behavior change.
- Maintain backward compatibility with ForgeMind.
- Never modify files outside approved scope.
- Never add dependencies without approval.
- Commit one logical unit — one step, one purpose.

### 2.3 Post-Implementation

The implementer must:

- Run the full test suite and record results.
- Run any step-specific verification commands.
- Inspect the complete diff: `git diff --cached`
- Perform manual verification of the change.
- Capture screenshots for any visible UI changes.
- Produce the completion report.
- Create one focused local commit.
- Confirm the working tree is clean after committing.
- Stop.

---

## 3. Implementer Prohibitions

The implementer must not:

| Prohibition | Reason |
|---|---|
| Approve its own work as production-ready | Independent review is required for high-risk changes |
| Hide test failures | All failures must be disclosed in the completion report |
| Delete or weaken tests to make a build pass | Zero tolerance — tests protect the product |
| Modify unrelated code | Scope creep creates unreviewed risk |
| Push to a remote | Requires explicit project-owner approval |
| Start the next roadmap step | Step boundaries are enforced |
| Rewrite architecture without approval | Architecture changes require ADRs |
| Replace stable code solely for style preference | Not an approved task |
| Add dependencies without approval | Dependency changes require review and approval |
| Expose secrets | Critical security violation |
| Silently change schemas or data formats | Compatibility contract is binding |
| Begin implementation before recording the baseline | Required for regression comparison |

---

## 4. Plan Format

Before multi-file changes, present the plan in this format:

```markdown
## Implementation Plan — <Step Name>

**Branch:** <branch name>
**Baseline commit:** <hash>

### Files to Create
- <path> — <purpose>

### Files to Modify
- <path> — <what changes and why>

### Architecture Impact
<description or "None">

### Security Impact
<description or "None">

### Privacy Impact
<description or "None">

### UI/UX Impact
<description or "None">

### Data / Migration Impact
<description or "None">

### Test Plan
<what will be tested and how>

### Rollback Plan
<how to revert if needed>
```

---

## 5. Completion Report

Use the template at:
[`COMPLETION_REPORT_TEMPLATE.md`](COMPLETION_REPORT_TEMPLATE.md)

The report is mandatory. An undocumented step is not a complete step.

---

## 6. Stop Conditions

See `AGENTS.md` Section 14. The implementer must stop and report when:

- A protected file appears to need modification outside the approved scope.
- A dependency is required but not approved.
- A schema change is required but migration approval is missing.
- A secret is found in staged files.
- An unexplained test regression occurs.
- The task cannot be completed within the approved scope.
