# MCP Sampling, Roots, and Notification Policy

- **Sampling**: Disabled by default (`assert_sampling_disabled()` raises `SamplingDisabledError`).
- **Roots**: Map exclusively to approved Step 52 workspace roots; renderer never sends raw paths.
- **Notifications**: Rate-limited to 20 notifications/second per server (`NotificationRateLimiter`).
