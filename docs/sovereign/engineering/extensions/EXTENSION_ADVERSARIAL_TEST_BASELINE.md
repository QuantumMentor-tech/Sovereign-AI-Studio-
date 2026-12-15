# Extension Adversarial Test Baseline (Step 57)

Verified in `services/sovereign-backend/tests/test_extensions_step57.py` and `apps/desktop/tests/unit/extensions-step57.test.tsx`:
- Unsupported MCP protocol versions (`2099-01-01`) are rejected.
- Remote MCP servers targeting `localhost` are blocked by Step 55 SSRF policy.
- Server-initiated MCP sampling is blocked (`SamplingDisabledError`).
- Notification flooding (>20/sec) is blocked (`NotificationFloodError`).
- `.sovplugin` path traversal (`../`) and native DLLs (`.dll`) are rejected.
- Forbidden permissions (`plugin.database.direct`, `plugin.renderer.inject`, `plugin.all-workspaces`) are rejected.
- Missing-signature and invalid-signature packages are quarantined and cannot be enabled.
- Permission-expanding updates fail without explicit approval.
- Three runtime crashes quarantine the plugin and revoke permissions.
- Desktop UI exposes no Install-and-Run, Load Module, Inject Renderer, or Allow Everything controls.
