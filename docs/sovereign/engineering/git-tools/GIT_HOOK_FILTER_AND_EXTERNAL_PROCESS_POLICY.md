# Git Hook, Filter, and External Process Policy

1. **Hook Execution Blocked**: `core.hooksPath` is forced to an empty backend-owned directory on every invocation. Repository-local `.git/hooks/*` scripts cannot execute.
2. **Custom Filters Blocked**: `filter_policy.assert_no_custom_filters()` scans `.gitattributes` and `.git/info/attributes` before Git operations and rejects any `filter=`, `diff=`, `merge=`, `clean=`, or `smudge=` directives with `CustomFilterBlockedError`.
3. **External Helpers Blocked**: `diff.external`, `merge.tool`, `core.fsmonitor`, `credential.helper`, and `GIT_SSH_COMMAND` are neutralized via environment and `-c` overrides.
4. **No Arbitrary Config Mutation**: `git config` is in `BLOCKED_GIT_SUBCOMMANDS`. If local `user.name` or `user.email` is missing during `commit`, the operation fails cleanly with instructions for the user to configure local identity.
