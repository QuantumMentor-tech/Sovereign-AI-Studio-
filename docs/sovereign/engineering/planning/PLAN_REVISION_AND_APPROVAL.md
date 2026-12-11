# Plan Revision and Approval (Step 45)

- **Approval**: Requires matching `expected_revision` and `valid` or `valid-with-warnings` validation result. Approved plans are immutable (`state = 'approved'`).
- **Revision**: `revise_plan` marks the prior plan `superseded` and creates a new editable plan version referencing `supersedes_plan_id`.
- **Expiration**: Default TTL is 24 hours.
