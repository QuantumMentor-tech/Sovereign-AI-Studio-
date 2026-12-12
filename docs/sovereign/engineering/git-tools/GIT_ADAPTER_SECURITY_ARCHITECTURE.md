# Git Adapter Security Architecture

```text
Approved Workspace Root (Step 52)
       ↓
Repository Discovery & Validation (real .git dir, non-bare, non-worktree, non-symlink)
       ↓
Dedicated Git Adapter (fixed trusted git executable, shell=False)
       ↓
Sanitized Git Environment & Config (-c core.hooksPath=..., GIT_CONFIG_GLOBAL=NUL/devnull)
       ↓
Read-Only Repository Inspection (status, diff, branches, history)
       ↓
Two-Phase Git Change Proposal (stage, unstage, branch, commit, revert)
       ↓
Human Approval & Step 48 Authorization Grant
       ↓
Per-Repository Exclusive Lock + Bounded Local Git Operation
       ↓
Repository Revalidation, Lock Release, and Startup Recovery
```

## Subcommand Allowlist & Blocklist
- **Allowed read-only**: `rev-parse`, `status`, `diff`, `branch`, `log`, `show`
- **Allowed local mutations**: `add`, `restore`, `checkout`, `switch`, `commit`, `revert`
- **Explicitly blocked**: `clone`, `fetch`, `pull`, `push`, `remote`, `rebase`, `merge`, `cherry-pick`, `stash`, `clean`, `reset`, `submodule`, `worktree`, `config`, `lfs`, `daemon`, `archive`, `filter-branch`
