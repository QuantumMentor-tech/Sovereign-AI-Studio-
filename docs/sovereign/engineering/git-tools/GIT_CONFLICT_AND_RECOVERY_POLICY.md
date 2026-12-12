# Git Conflict and Recovery Policy

- **Optimistic Concurrency**: Proposals store `expected_head`, `expected_branch`, and `expected_repo_revision`. If the repository advances before `apply`, the proposal transitions to `conflicted` without mutating the working tree or index.
- **Exclusive Per-Repository Locking**: Concurrent mutations on the same `repository_id` raise `RepositoryLockError` (`HTTP 409`).
- **Revert Conflicts**: `revert-commit` uses `git revert --no-commit` / `git revert --no-edit`; if conflicts occur, `git revert --abort` is attempted and the repository is marked `conflicted` with a safe recommendation.
- **Startup Recovery**: On backend startup (`lifecycle.py`), `GitToolsService.recover_on_startup()` marks any leftover `running` or `queued` operations as `interrupted`, removes expired locks, and expires stale proposals.
