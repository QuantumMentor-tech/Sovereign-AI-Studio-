# Chaos and Failure-Injection Verification

`services/sovereign-backend/tests/test_execution_step49.py` verifies:
- Single-use authorization grant consumption and replay rejection
- Unsupported execution kind rejection (`shell`, `file-write`, `web-research`, `agent-delegation`, `parallel-agent`)
- Bounded retry recovery on transient runtime failures
- Approved fallback transition on exhausted retries (skipping unapproved external fallback)
- Human checkpoint pause/approve/resume lifecycle
- Startup orphan detection (`interrupted` + `outcome_unknown_warning`) and resume
- Logical rollback (`full-run` and `from-step`)
- Output size bounds (`<= 512 KiB`) and secret redaction
