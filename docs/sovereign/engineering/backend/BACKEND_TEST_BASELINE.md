# Backend Test Baseline — Sovereign AI Studio

## Test Strategy

Backend tests use `starlette.testclient.TestClient` (included with FastAPI/Starlette) for ASGI integration testing. No external server is started for unit/integration tests. A separate subprocess smoke test verifies real startup behavior.

## Unit Tests

Pure Python tests with no HTTP. Cover:
- `test_configuration.py` — Settings validation, defaults, token checks
- `test_lifecycle.py` — ServiceState transitions
- `test_logging_redaction.py` — Redaction logic
- `test_server_socket.py` — Socket binding, port assignment, startup descriptor format
- `test_startup_protocol.py` — Descriptor schema validation

## ASGI Tests

Use `TestClient` with injected settings. Cover:
- `test_app_factory.py` — Application factory, docs policy, state isolation
- `test_authentication.py` — Bearer auth, wrong tokens, constant-time comparison
- `test_health_endpoints.py` — Liveness and readiness endpoints
- `test_metadata_endpoint.py` — Runtime metadata, capability truthfulness
- `test_error_contract.py` — Error envelopes, stable codes, no stack traces
- `test_request_context.py` — Request ID assignment and preservation
- `test_request_limits.py` — Size enforcement, 413 responses
- `test_security_headers.py` — Security header presence
- `test_host_policy.py` — Host header validation
- `test_openapi_policy.py` — Documentation disabled by default

## Socket Tests

`test_server_socket.py` — Direct socket binding tests. Verify loopback-only, ephemeral port, socket cleanup.

## Subprocess Smoke Tests

`scripts/smoke_backend.py` — Starts a real backend process, reads the startup descriptor, calls all endpoints, verifies authentication, checks request IDs, verifies CORS absence, verifies token is not leaked, terminates cleanly.

## Authentication Tests

`test_authentication.py` — Missing header, wrong scheme, empty token, wrong token, correct token, WWW-Authenticate header, consistent non-enumerating message, constant-time comparison.

## Security Tests

`test_security_headers.py` — All required security headers.  
`test_host_policy.py` — Host rejection.  
`test_no_external_network.py` — No external URLs in source.

## Error Tests

`test_error_contract.py` — 401, 404, 405, 413, validation error envelopes. No stack traces, no Python class names, stable codes.

## Logging Tests

`test_logging_redaction.py` — 13 redaction scenarios including nested dicts, mixed casing, unknown types.

## Package-Boundary Tests

`test_package_boundaries.py` — AST-based scan of all source files. Fails on forbidden imports (electron, desktop, forgemind, torch, openai, etc.).

## No-Network Tests

`test_no_external_network.py` — Source scan for external URLs. Socket mock verifies no external connections during app creation.

## CLI Tests

`test_cli.py` — Help, version, doctor (with/without token), print-config redaction, no `--auth-token` option.

## Commands

```bash
# Run all backend tests
uv run --project services/sovereign-backend pytest -p no:cacheprovider services/sovereign-backend/tests

# Run smoke test
uv run --project services/sovereign-backend python services/sovereign-backend/scripts/smoke_backend.py

# Run verification
uv run --project services/sovereign-backend python services/sovereign-backend/scripts/verify_backend.py
```

## Test Environment

- No real tokens committed
- No persistent files
- No external network
- No fixed ports (ephemeral only in socket tests)
- Environment is isolated per test session

## Known Limitations

- TestClient uses anyio internally — warnings from Python 3.14 about deprecated asyncio.iscoroutinefunction are expected and harmless
- Cross-platform subprocess behavior may differ slightly on macOS/Linux
- No GPU or model file dependencies

## Step 20 Handoff

Step 20 tests will add:
- Desktop-to-backend IPC tests
- Process lifecycle tests (Electron spawns backend)
- Token handoff security tests
- Connection retry tests
- Graceful desktop-close shutdown tests
