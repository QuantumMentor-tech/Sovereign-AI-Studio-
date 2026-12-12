# Git Environment and Configuration Isolation

Every Git subprocess receives a minimal, sanitized environment:
- `GIT_TERMINAL_PROMPT=0`
- `GIT_ASKPASS=""` / `SSH_ASKPASS=""`
- `GIT_CONFIG_NOSYSTEM=1`
- `GIT_CONFIG_GLOBAL=/dev/null` (or `NUL` on Windows)
- `HOME` pinned to a dedicated backend `git_sandbox/home` directory
- `GIT_SSH_COMMAND="false"`
- `GIT_ALLOW_PROTOCOL=""`

Every invocation also injects fixed `-c` flags before the subcommand:
- `core.hooksPath=<empty_sandbox_hooks_dir>`
- `core.fsmonitor=false`
- `core.pager=cat`
- `credential.helper=`
- `diff.external=`
- `merge.tool=`
- `gc.auto=0`
