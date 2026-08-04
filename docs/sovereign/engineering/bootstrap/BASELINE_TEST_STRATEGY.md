# Baseline Test Strategy

> **Status:** Phase 2 Step 12

---

## Three Test Groups

### Group A: Legacy ForgeMind Baseline

**Path:** `tests/` (excluding `tests/foundation/`)
**Command:** `python -m pytest -p no:cacheprovider`
**Purpose:** Detect legacy regressions, preserve original behavior

| Metric | Step 11 Baseline | Step 12 Result | Difference |
|---|---|---|---|
| Collected | 123 | 123 | 0 |
| Passed | 103 | 103 | 0 |
| Failed | 11 | 11 | 0 (pre-existing) |
| Skipped | 9 | 9 | 0 |

Pre-existing failures are in `tests/test_cli_smoke.py` — known from the original ForgeMind baseline.

### Group B: Sovereign Foundation Tests

**Path:** `tests/foundation/`
**Command:** `uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation`
**Purpose:** Validate repository bootstrap, configuration, manifests, security boundaries

| Metric | Step 12 Result |
|---|---|
| Collected | 78 |
| Passed | 78 |
| Failed | 0 |
| Skipped | 0 |

### Group C: Combined Repository Suite

**Command:** `python -m pytest -p no:cacheprovider`
**Purpose:** Detect interaction problems, verify no collection conflicts

| Metric | Step 12 Result |
|---|---|
| Collected | 201 |
| Passed | 181 |
| Failed | 11 (pre-existing ForgeMind) |
| Skipped | 9 |

---

## Regression Rules

A Step 12 commit is blocked by:
- New ForgeMind test failures
- Changed ForgeMind test behavior without approval
- ForgeMind CLI regression
- Foundation test failure
- Secret-protection test failure
- Lockfile reproducibility failure
- Bootstrap check failure
- Bootstrap utility mutation during check mode
- Unexplained combined-suite collection error

---

## Test Isolation

- Foundation tests do not import ForgeMind internals
- Foundation tests do not require network access, GPU, or model files
- Foundation tests clean up any temporary files they create
- Legacy tests remain isolated in `tests/` (non-foundation)
- Foundation tests live exclusively in `tests/foundation/`

---

## Step 13 Handoff

When Phase 3 Step 13 begins:
- Group A remains unchanged
- Group B will gain desktop foundation tests
- Group C will reflect the combined increase
- Report each group separately — never combine totals without group breakdown
