# Recovery and Restart Policy

- A `sovereign_execution_recovery_checkpoints` snapshot is persisted after each completed step.
- On backend startup, `recover_orphaned_runs_on_startup()` transitions any in-flight runs (`queued`, `validating`, `running`, `cancelling`) to `interrupted`.
- If an external provider step was in flight, `outcome_unknown_warning` is set to `true`.
- Users may inspect `GET /api/v1/executions/{id}/recovery-options` and either resume (`POST /resume`) or roll back (`POST /rollback`).
