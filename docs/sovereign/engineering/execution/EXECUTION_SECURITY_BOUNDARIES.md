# Execution Security Boundaries

- Renderer never contacts the backend directly or receives bearer tokens.
- Electron Main validates IPC payloads and forwards authenticated requests to loopback FastAPI.
- No arbitrary code execution, shell, filesystem write/delete, email, publication, or dynamic plugin loading is permitted in Step 49.
- Emergency Stop blocks `external-provider` execution immediately.
