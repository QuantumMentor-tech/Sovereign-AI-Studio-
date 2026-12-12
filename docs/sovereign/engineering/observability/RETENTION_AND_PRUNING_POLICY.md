# Retention and Pruning Policy

- Configurable range: `7` to `365` days.
- Defaults: task history `90d`, security audit `180d`, performance metrics `30d`, completed events `90d`, failed events `180d`.
- Bounded batch pruning (`500` records/batch) preserves active tasks, active executions, and unresolved recovery records.
