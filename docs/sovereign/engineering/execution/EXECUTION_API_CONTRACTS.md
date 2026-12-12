# Execution API Contracts

13 authenticated endpoints under `/api/v1/`:
- `POST /api/v1/plans/{plan_id}/executions`
- `GET /api/v1/executions`
- `GET /api/v1/executions/{execution_run_id}`
- `GET /api/v1/executions/{execution_run_id}/steps`
- `GET /api/v1/executions/{execution_run_id}/outputs`
- `POST /api/v1/executions/{execution_run_id}/cancel`
- `POST /api/v1/executions/{execution_run_id}/resume`
- `POST /api/v1/executions/{execution_run_id}/terminate`
- `POST /api/v1/executions/{execution_run_id}/rollback`
- `GET /api/v1/executions/{execution_run_id}/recovery-options`
- `POST /api/v1/execution-checkpoints/{checkpoint_id}/approve`
- `POST /api/v1/execution-checkpoints/{checkpoint_id}/reject`
- `POST /api/v1/execution-checkpoints/{checkpoint_id}/request-revision`
