# Testing and Quality Standards

> **Status:** Defined — Phase 2 Step 8

---

## 1. Required Test Levels

| Level | What it tests | Location |
|---|---|---|
| Unit | Single function, class, or module in isolation | Co-located with source (`tests/` near source) |
| Component | React component behavior and states | `apps/desktop/tests/component/` |
| Contract | Adapter input/output against declared schema | `tests/integration/` or near adapter |
| Integration | Multiple components working together | `tests/integration/` |
| End-to-end | Full user workflows through desktop + backend | `tests/end-to-end/` |
| Security | Trust boundaries, permission enforcement | `tests/security/` |
| Privacy | No unapproved data transfer | `tests/security/` or `tests/integration/` |
| Compatibility | Legacy artifact formats, checkpoint round-trips | `tests/integration/` |
| Visual regression | UI pixel-level stability | `apps/desktop/tests/visual/` |
| Accessibility | ARIA, keyboard, contrast | `apps/desktop/tests/component/` |
| Performance | Latency, memory, throughput | `tests/performance/` |
| Stress | Sustained load, recovery | `tests/performance/` |
| Migration | Schema migrations from clean and upgraded states | `tests/integration/` |
| Rollback | Restoration procedures work | `tests/integration/` |

---

## 2. Test Rules

**Determinism:**
- Tests must produce the same result on every run on the same machine
- Tests that require randomness must seed the random number generator

**No cloud dependencies by default:**
- Tests must not call real external APIs
- Provider tests must use mock/stub implementations
- If a specific test requires a real provider, it must be explicitly gated (e.g., `@pytest.mark.integration`)

**No private user data:**
- Tests must use synthetic data only
- Tests must not read from `data/processed/corpus_clean.txt` or similar private artifacts
- ForgeMind tests that require artifacts must skip gracefully if artifacts are absent

**No persistent artifacts from tests:**
- Tests must not leave files, database records, or checkpoints behind
- Use `tmp_path` (pytest) or `tmpdir` for all file-writing tests
- Tests must clean up resources in `teardown` or `finally` blocks

**Required test categories for every new feature:**
- Test the success path
- Test at least one failure path
- Test cancellation (if the feature supports cancellation)
- Test permission denial (if the feature is permission-controlled)
- Test invalid input (for any function that accepts user-provided data)

---

## 3. Coverage Expectations

Do not define one universal percentage as the only quality goal.

**Require comprehensive coverage for:**
- Security boundary enforcement code
- Permission enforcement logic
- Database migration scripts
- Checkpoint compatibility code
- Tokenizer format handling
- Tool execution with rollback support
- File modification workflows
- Cancellation handling
- Provider adapter error paths
- Secret handling functions

**Coverage enforcement is configured in later steps.** Step 8 documents the requirements.
Step 10 or Step 12 configures the tooling.

---

## 4. Regression Rule

**Every bug fix must include a regression test** where technically feasible.

The regression test must:
- Reproduce the original failure condition
- Pass after the fix
- Remain in the test suite permanently
- Have a comment explaining what bug it prevents

```python
def test_checkpoint_load_with_missing_next_iteration_field():
    """
    Regression test for issue: checkpoint loading silently succeeded even when
    next_iteration field was absent, causing incorrect resume behavior.
    Fixed in: SOV-BUGFIX-047
    """
    payload = {
        "checkpoint_version": 1,
        "iteration": 5,
        # next_iteration intentionally missing
        "model_state_dict": {},
        "optimizer_state_dict": {},
        "train_config": {},
        "model_config": {},
        "tokens_seen": 0,
    }
    with pytest.raises(CheckpointLoadError):
        validate_checkpoint_payload(payload)
```

---

## 5. UI Testing Requirements

**Every interactive UI component must have tests for:**
- Default rendering
- Hover and focus states (visual regression)
- Loading state
- Empty state
- Error state
- Disabled state
- Permission-required state
- Keyboard navigation (can be operated without mouse)
- Screen reader accessibility (ARIA roles and labels)

**Visual regression baselines:**
- Established for every major page/view
- Updated only through intentional, reviewed changes
- Screenshots stored in `apps/desktop/tests/visual/baselines/`

---

## 6. ForgeMind Test Protection

The existing ForgeMind test suite (`tests/` at repository root) must:
- Continue passing with no new failures throughout migration
- Never have test assertions weakened to accommodate migration changes
- Be run as a gate on every commit that touches ForgeMind-adjacent code
- Be the final verification before any ForgeMind migration step is declared complete

**Test count monitoring:** The total number of ForgeMind tests must not decrease without
a documented reason. A decrease is a signal that tests were deleted to hide failures.
