# Human Approval Gate Policy (Step 48)

- Gate kinds: `external-data-transfer`, `external-cost`, `persistent-change`, `send-communication`, `publish-content`, `high-risk-output`, `fallback-route`, `sensitive-data-use`, `destructive-action`, `credential-change`, `security-setting-change`.
- Approvals require explicit `confirmation=true` and matching `expected_revision`. Critical risk cannot be approved.
