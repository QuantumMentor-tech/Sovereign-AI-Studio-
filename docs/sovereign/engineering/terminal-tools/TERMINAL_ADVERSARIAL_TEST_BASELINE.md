# Terminal Adversarial Test Baseline

`services/sovereign-backend/tests/test_terminal_tools_step53.py` verifies rejection of shell metacharacters, blocked package manager subcommands (`install`, `add`, `dlx`, `publish`), unapproved executables, restricted-host project execution, ANSI escape injection, secret redaction, timeout cleanup, and startup orphan recovery.
