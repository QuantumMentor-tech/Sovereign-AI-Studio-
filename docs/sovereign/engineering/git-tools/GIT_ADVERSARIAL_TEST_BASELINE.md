# Git Adversarial Test Baseline (Step 54)

Verified in `services/sovereign-backend/tests/test_git_tools_step54.py` and `apps/desktop/tests/unit/git-tools-step54.test.tsx`:
1. Bare repositories and `.git` gitfiles (linked worktrees / submodules) are rejected as `unsupported`.
2. `.gitattributes` custom `filter=`, `diff=`, `merge=`, `clean=`, and `smudge=` directives raise `CustomFilterBlockedError`.
3. Remote and destructive subcommands (`clone`, `fetch`, `pull`, `push`, `remote`, `rebase`, `merge`, `cherry-pick`, `stash`, `clean`, `reset`, `submodule`, `worktree`, `config`, `lfs`) raise `GitInvocationPolicyError`.
4. Invalid branch names (`-evil`, `a..b`, `foo@{bar}`, `name.lock`, `a//b`, spaces, `HEAD`) raise `BranchValidationError`.
5. Protected files (`.env`) have diff contents redacted.
6. Author emails in commit history are redacted to domain/presence only.
7. Missing local `user.name`/`user.email` fails commit cleanly without mutating Git config.
8. Concurrent repository locks raise `RepositoryLockError`.
9. Startup recovery interrupts crashed operations and clears expired locks.
10. Desktop UI renders no Clone, Pull, Push, Force Push, or Reset Hard controls.
