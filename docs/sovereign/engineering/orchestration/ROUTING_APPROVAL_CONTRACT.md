# Routing Approval Contract (Step 44)

- **Decision TTL**: 15 minutes (`900` seconds). Expired decisions cannot be approved and must be refreshed.
- **Approval**: Requires matching `expected_revision`, revalidates gateway/policy state, transitions `decision_state` to `approved`, and **does not execute** the route in Step 44.
- **Rejection & Refresh**: `reject` preserves the task request; `refresh` supersedes active decisions and recomputes candidates and expiration.
- **Policy-Blocked / Unsupported**: Cannot be approved through ordinary UI.
