# Clean Environment Reproduction

> **Status:** Defined — Phase 2 Step 12
> **Purpose:** Verify the Step 12 commit is reproducible from a clean checkout

---

## Procedure

1. Use an isolated temporary directory or a separate Git worktree.
2. Check out the Step 12 commit: `git checkout <step-12-commit>`
3. Verify exact tool versions (Node 26.6.0, pnpm 11.20.0, Python 3.14.6, uv 0.12.1).
4. Confirm no real `.env` file exists.
5. Confirm no private local config exists.
6. Run locked pnpm synchronization: `pnpm install --frozen-lockfile`
7. Run locked uv synchronization: `uv sync --project services/sovereign-backend --group dev --frozen`
8. Run bootstrap check: `python scripts/bootstrap.py check`
9. Run foundation tests: `uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation`
10. Run legacy tests: `python -m pytest -p no:cacheprovider tests/`
11. Run combined tests: `python -m pytest -p no:cacheprovider`
12. Verify Git status is clean.
13. Remove the isolated environment.

---

## Restrictions

- Do not delete the active repository during cleanup.
- Do not run destructive cleanup in the primary worktree.
- Do not copy private datasets, checkpoints, or credentials.
- Do not require cloud providers or model downloads.

---

## Expected Results

| Metric | Expected |
|---|---|
| Foundation collected | 78 |
| Foundation passed | 78 |
| Legacy passed | 103 |
| Legacy pre-existing failures | 11 |
| Combined passed | 181 |
| Git status after | Clean |

---

## Current Limitations

Cross-platform verification was performed on Windows only in Step 12.
macOS and Linux verification is planned for Phase 3.
