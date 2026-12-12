# Human Checkpoints

- Steps with `execution_kind == "human-checkpoint"` pause the run in `paused-for-human` and create a `pending` record in `sovereign_execution_human_checkpoints`.
- `approve` marks the step `completed` and resumes the run.
- `reject` marks the step and run `failed`.
- `request-revision` cancels the run with `revision_requested` so the user can revise the plan.
