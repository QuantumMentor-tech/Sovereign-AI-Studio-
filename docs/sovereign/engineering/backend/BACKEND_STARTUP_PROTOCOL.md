# Backend Startup Protocol — Sovereign AI Studio

## Purpose

The startup protocol defines how the backend process signals successful startup to a consumer (Electron main in Step 20). It separates startup discovery (stdout) from operational logs (stderr).

## Protocol Version

`1.0` — defined in `version.py` as `STARTUP_PROTOCOL_VERSION`.

## Standard Output Contract

After successful startup, exactly one line is emitted to stdout:

```
SOVEREIGN_BACKEND_READY <JSON>
```

- The prefix `SOVEREIGN_BACKEND_READY` is stable and version-independent.
- The JSON follows immediately after a single space.
- The line contains no newlines within the JSON.
- The output is flushed immediately (`flush=True`).
- All log output remains on stderr — stdout carries only the descriptor.

## Standard Error Contract

All structured JSON log events go to stderr. These include startup events, request completion events, shutdown events, and error events. Consumers must not attempt to parse stderr as startup descriptors.

## Ready Prefix

```
SOVEREIGN_BACKEND_READY
```

This prefix is defined in `constants.py` as `STARTUP_DESCRIPTOR_PREFIX`. It will not change in minor protocol revisions.

## Ready JSON Schema

```json
{
  "startup_protocol_version": "1.0",
  "service": "sovereign-backend",
  "host": "127.0.0.1",
  "port": 56789,
  "pid": 12345,
  "backend_version": "0.1.0",
  "api_protocol_version": "1.0"
}
```

| Field | Type | Description |
|---|---|---|
| `startup_protocol_version` | string | Protocol version for parsing compatibility |
| `service` | string | Always `sovereign-backend` |
| `host` | string | Bound host — always `127.0.0.1` |
| `port` | integer | Actual OS-assigned port |
| `pid` | integer | Backend process ID |
| `backend_version` | string | Backend service version |
| `api_protocol_version` | string | API contract version |

## Ephemeral-Port Discovery

1. Backend pre-binds a socket to `127.0.0.1:0`.
2. OS assigns an available port.
3. Actual port is read from `sock.getsockname()`.
4. Port is included in the descriptor before Uvicorn starts.
5. Consumer parses the descriptor to discover the port.

## Failure Behavior

- On failure, the process exits nonzero.
- No `SOVEREIGN_BACKEND_READY` prefix is emitted.
- A safe error message is written to stderr.
- The socket is closed before exit.

## Timeout Expectations

Consumer should wait up to `SOVEREIGN_BACKEND_STARTUP_TIMEOUT_SECONDS` (default: 20 seconds) for the descriptor line. If no descriptor arrives within the timeout, the consumer should kill the child process and report startup failure.

## Secret Exclusion

The startup descriptor never includes:
- Authentication token
- Environment variables
- File paths
- User information
- Hostname (only the loopback address)

## Parsing Rules

1. Read stdout line by line.
2. Ignore lines that do not start with `SOVEREIGN_BACKEND_READY`.
3. When the prefix is found, extract the JSON suffix.
4. Parse JSON and extract `host`, `port`, and other fields.
5. Verify `startup_protocol_version == "1.0"` before proceeding.
6. Stop reading stdout after the descriptor is received.

## Shutdown Rules

On SIGTERM or SIGINT, the server transitions to stopping → stopped, completes active requests within the graceful timeout, and exits.

## Step 20 Consumer Responsibilities

- Spawn the backend with `child_process.spawn` (not `exec`).
- Pass the token in the child `env`.
- Read stdout line by line for the descriptor.
- Store the discovered port in main-process memory.
- Use the token + port for all subsequent authenticated requests.
- Send SIGTERM on desktop close.

## Compatibility Policy

Breaking changes to the startup descriptor require a `startup_protocol_version` bump.
