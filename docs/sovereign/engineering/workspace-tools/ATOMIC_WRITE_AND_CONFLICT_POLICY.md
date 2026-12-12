# Atomic Write and Conflict Policy

- `atomic_write_utf8` writes to a temporary sibling file, flushes, fsyncs, verifies SHA-256 digest, atomically replaces via `os.replace`, and cleans up on error.
- Pre-apply digest mismatch raises `workspace-change-conflict`.
