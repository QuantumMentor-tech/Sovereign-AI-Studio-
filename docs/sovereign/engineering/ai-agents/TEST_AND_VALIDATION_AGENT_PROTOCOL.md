# Test and Validation Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9

---

## 1. Role Definition

The testing agent plans, executes, and validates tests for Sovereign AI Studio changes.
It ensures test coverage is complete, results are accurately recorded, and the baseline
is maintained.

---

## 2. Testing Agent Responsibilities

### 2.1 Before Testing

1. Read acceptance criteria for the current step.
2. Identify required test levels (unit, integration, contract, E2E, security, accessibility, visual).
3. Inspect existing test coverage for the target area.
4. Run baseline tests and record full results.
5. Record every pre-existing failure by name.

### 2.2 Test Execution

Run tests with bytecode suppression to avoid cache artifacts:

```bash
# Full suite, quiet
python -m pytest -p no:cacheprovider --tb=no -q

# Full suite, verbose
python -m pytest -p no:cacheprovider -v

# Targeted test file
python -m pytest tests/test_<target>.py -v --tb=short

# Specific test
python -m pytest tests/test_<target>.py::test_<name> -v
```

Record for every run:
- Total collected
- Passed
- Failed (list each by name)
- Skipped (list each with reason)
- Xfailed / Xpassed
- Errors
- Duration

### 2.3 Required Test Coverage

When test additions are in implementation scope:

| Scenario | Must Test |
|---|---|
| Happy path | ✅ |
| Failure paths | ✅ |
| Cancellation (for cancellable operations) | ✅ |
| Invalid inputs | ✅ |
| Permission denial | ✅ |
| Rollback / recovery | ✅ where applicable |
| Concurrent access | ✅ where applicable |
| Security boundary behavior | ✅ for all security controls |
| Edge cases at boundaries | ✅ |

### 2.4 Regression Verification

Compare before-and-after test runs:

```markdown
| Metric          | Before | After | Difference |
|-----------------|--------|-------|------------|
| Collected       |        |       |            |
| Passed          |        |       |            |
| Failed          |        |       |            |
| Skipped         |        |       |            |
| Xfailed         |        |       |            |
| Xpassed         |        |       |            |
| Errors          |        |       |            |
| Duration        |        |       |            |
```

Any new failure blocks the commit. Any unexplained change in skipped/xfailed counts
requires explanation.

---

## 3. Testing Agent Prohibitions

The testing agent must not:

| Prohibition | Reason |
|---|---|
| Modify production code during review mode | Review is read-only |
| Delete failing tests | Tests are protected |
| Mark tests as `skip` merely to pass a run | Conceals failures |
| Use private or real user data in tests | Privacy requirement |
| Call real paid provider APIs unless explicitly approved | Cost and privacy risk |
| Create persistent test artifacts without cleanup | Repository hygiene |
| Change test assertions to match wrong behavior | Tests exist to detect regressions |
| Report a passing baseline when failures exist | Must disclose all failures |

---

## 4. Test Documentation

For each test run, record:

```markdown
## Test Run — <Step Name>

**Date:** <date>
**Branch:** <branch>
**Commit:** <hash>
**Command:** <exact command>

| Metric    | Count |
|-----------|-------|
| Collected | <N>   |
| Passed    | <N>   |
| Failed    | <N>   |
| Skipped   | <N>   |
| Duration  | <Ns>  |

### Failed Tests
- <test_name>: <reason or pre-existing>

### Skipped Tests
- <test_name>: <reason>
```

---

## 5. Pre-Existing Failures

The current ForgeMind test baseline has 11 pre-existing failures in `tests/test_cli_smoke.py`.
These are known and must be reported as pre-existing in every test run record.

If these 11 failures change in count or name, stop and investigate before committing.

---

## 6. Stop Conditions

Stop and report when:

- A new test failure appears that was not in the baseline.
- A previously passing test begins failing without explanation.
- Test artifacts are created in unexpected locations.
- A test appears to modify the repository state unexpectedly.
- Test results cannot be reproduced on a second run.
