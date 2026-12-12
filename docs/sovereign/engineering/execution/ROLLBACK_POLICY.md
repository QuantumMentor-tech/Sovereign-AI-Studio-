# Rollback Policy

- Supported scopes: `full-run` and `from-step`.
- Logical rollback marks affected `sovereign_execution_step_outputs` rows `is_active = 0, rolled_back = 1`, marks affected steps `rolled-back`, transitions the run to `rolled-back`, and records audit rows in `sovereign_execution_rollbacks` and `sovereign_execution_rollback_actions`.
