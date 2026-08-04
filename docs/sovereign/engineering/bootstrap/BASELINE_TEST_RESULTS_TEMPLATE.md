# Baseline Test Results Template

> Copy this template for each step's test run record.

---

```markdown
# Test Results — Phase <N> Step <N>: <Step Name>

## Environment

| Field | Value |
|---|---|
| Date | YYYY-MM-DD |
| OS | Windows / macOS / Linux |
| Architecture | x86_64 / arm64 |
| Git commit | <hash> |
| Node version | <version> |
| pnpm version | <version> |
| Python version | <version> |
| uv version | <version> |
| pytest version | <version> |
| Network mode | offline / network-assisted |

## Group A: Legacy ForgeMind Tests

**Command:** `python -m pytest -p no:cacheprovider tests/ --ignore=tests/foundation`
**Or isolated:** `python -m pytest -p no:cacheprovider tests/test_*.py`

| Metric | Count |
|---|---|
| Collected | |
| Passed | |
| Failed | |
| Skipped | |
| Pre-existing failures | 11 |

**New failures (blocks commit if > 0):** None

## Group B: Foundation Tests

**Command:** `uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation`

| Metric | Count |
|---|---|
| Collected | |
| Passed | |
| Failed | |
| Skipped | |

## Group C: Combined Suite

**Command:** `python -m pytest -p no:cacheprovider`

| Metric | Count |
|---|---|
| Collected | |
| Passed | |
| Failed | |
| Skipped | |

## CLI Verification

| Command | Exit Code | Notes |
|---|---|---|
| `python main.py --help` | | |
| `python main.py --status` | | |

## Lockfile Checks

| File | Status |
|---|---|
| pnpm-lock.yaml | Present / Reproducible |
| services/sovereign-backend/uv.lock | Present / Reproducible |

## Bootstrap Check

`python scripts/bootstrap.py check` exit code: <N>

## Final Status

Pass / Fail — <reason if fail>
```
