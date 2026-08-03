# Step Execution Template

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9
> **Usage:** Copy and fill out at the start of every implementation step.

---

```markdown
# Step Execution Plan — Phase <N> Step <N>: <Step Name>

## 1. Step Identity

| Field | Value |
|---|---|
| Phase | <N> |
| Step | <N> |
| Step name | <name> |
| Branch | <branch name> |
| Agent role | Implementer |
| Agent | <identifier if applicable> |
| Date | <date> |

## 2. Objective

<One paragraph describing what this step must accomplish>

## 3. Prerequisites Verification

| Prerequisite | Status | Evidence |
|---|---|---|
| Prior step committed | ☐ / ✅ | <commit hash> |
| Prior step branch exists | ☐ / ✅ | <branch name> |
| Required documents exist | ☐ / ✅ | <list> |
| Working tree clean | ☐ / ✅ | `git status --short` output |
| On correct branch | ☐ / ✅ | `git rev-parse --abbrev-ref HEAD` output |
| Legacy baseline tag valid | ☐ / ✅ | `forgemind-legacy-v0.1.0` |

## 4. Current Repository State

**Branch:** <branch>
**HEAD commit:** <hash>
**Working tree:** Clean / <list changes>

```bash
# git status output
```

## 5. Baseline Test Results

**Command:** `python -m pytest -p no:cacheprovider --tb=no -q`

| Metric | Count |
|---|---|
| Collected | <N> |
| Passed | <N> |
| Failed | <N> |
| Skipped | <N> |
| Duration | <Ns> |

**Pre-existing failures:**
- <test_name> — <reason>

## 6. Protected Files and Systems

Files that must NOT be modified in this step:

| File / System | Reason |
|---|---|
| `main.py` | ForgeMind CLI — protected |
| `src/` | ForgeMind source — protected |
| `tests/` | ForgeMind tests — protected |
| `config/` | ForgeMind config — protected |
| `requirements.txt` | Dependencies — no changes approved |
| `pyproject.toml` | Dependencies — no changes approved |
| <others per step> | <reason> |

## 7. Approved Files to Create

| File | Purpose | Justification |
|---|---|---|
| <path> | <purpose> | <why this step requires it> |

## 8. Approved Files to Modify

| File | Change Description | Justification |
|---|---|---|
| <path> | <what changes> | <why> |

## 9. Files Not to Touch

| File | Reason |
|---|---|
| <path> | <out of scope / protected> |

## 10. Implementation Plan

### 10.1 High-Level Plan

<Numbered list of implementation actions>

### 10.2 File-by-File Plan

#### <file 1>
- <specific changes>

#### <file 2>
- <specific changes>

## 11. Architecture Impact

<Description of any architectural change, or "None for this step">

## 12. Security Impact

<Description of security considerations, or "None — documentation-only step">

## 13. Privacy Impact

<Description of privacy considerations, or "None — documentation-only step">

## 14. UI/UX Impact

<Description of UI/UX impact, or "None — no UI changes in this step">

## 15. Data and Migration Impact

<Description of data or migration impact, or "None">

## 16. Test Plan

| Test Type | What to Test | Command |
|---|---|---|
| Regression | ForgeMind baseline | `python -m pytest -p no:cacheprovider --tb=no -q` |
| <type> | <description> | <command> |

## 17. Manual Verification Plan

<Steps for manual verification beyond automated tests>

## 18. Rollback Plan

**Rollback command:** `git checkout <prior-step-commit>`
**Artifacts to restore:** <list or N/A>
**Database:** <N/A or restore procedure>

## 19. Stop Conditions for This Step

<List of specific conditions that would cause this step to stop, in addition to universal conditions>

## 20. Acceptance Criteria

<Numbered list — each item must be verifiably true for the step to be complete>

## 21. Completion Report Requirements

Produce the completion report using:
[`COMPLETION_REPORT_TEMPLATE.md`](COMPLETION_REPORT_TEMPLATE.md)

## 22. Next-Step Prohibition

**Phase <N> Step <N+1> must not be started until the project owner explicitly requests it.**
```
