# Backend Configuration Contract — Sovereign AI Studio

## Environment Variable Reference

All variables use the `SOVEREIGN_BACKEND_` prefix.

| Variable | Type | Default | Required | Secret | Validation |
|---|---|---|---|---|---|
| `SOVEREIGN_BACKEND_AUTH_TOKEN` | `str` | — | **Yes** | **Yes** | Min 32 chars, no whitespace, no control chars |
| `SOVEREIGN_BACKEND_HOST` | `str` | `127.0.0.1` | No | No | Must be exactly `127.0.0.1` |
| `SOVEREIGN_BACKEND_PORT` | `int` | `0` | No | No | 0–65535 (0 = ephemeral) |
| `SOVEREIGN_BACKEND_LOG_LEVEL` | `str` | `INFO` | No | No | DEBUG, INFO, WARNING, ERROR, CRITICAL |
| `SOVEREIGN_BACKEND_ENABLE_API_DOCS` | `bool` | `false` | No | No | true/1/yes = enabled |
| `SOVEREIGN_BACKEND_MAX_REQUEST_BYTES` | `int` | `1048576` | No | No | > 0 |
| `SOVEREIGN_BACKEND_STARTUP_TIMEOUT_SECONDS` | `int` | `20` | No | No | > 0 |
| `SOVEREIGN_BACKEND_SHUTDOWN_TIMEOUT_SECONDS` | `int` | `10` | No | No | > 0 |

## Secret Handling

`SOVEREIGN_BACKEND_AUTH_TOKEN` is stored as `pydantic.SecretStr`. After loading, the key is removed from `os.environ` so it cannot be accessed through environment inspection later in the process lifecycle.

## Redacted Display

The `print-config` CLI command shows `[configured]` for the token — never the value.

## No .env Policy

This service does not use `.env` files. Environment variables are passed through the process environment only. No dotenv loading is present in the backend source.

## No Committed Token Policy

Real tokens must never be committed to version control. The `SOVEREIGN_BACKEND_AUTH_TOKEN` key is not present in any `.env.example` or documented configuration file.

## Future Electron Ownership (Step 20)

In Step 20, Electron main will:
1. Generate a cryptographically secure token using `crypto.randomBytes`.
2. Pass it to the backend subprocess via the `env` option of `child_process.spawn`.
3. Retain the token in main-process memory only.
4. Use the token to authenticate all IPC-proxied backend requests.

## Development Setup — Windows PowerShell

```powershell
$env:SOVEREIGN_BACKEND_AUTH_TOKEN = "your-dev-token-at-least-32-chars-long"
uv run --project services/sovereign-backend python -m sovereign_backend serve
```

## Development Setup — POSIX Shell

```bash
export SOVEREIGN_BACKEND_AUTH_TOKEN="your-dev-token-at-least-32-chars-long"
uv run --project services/sovereign-backend python -m sovereign_backend serve
```

## Generating a Safe Token

```python
import secrets
print(secrets.token_hex(32))  # 64-character hex string
```
