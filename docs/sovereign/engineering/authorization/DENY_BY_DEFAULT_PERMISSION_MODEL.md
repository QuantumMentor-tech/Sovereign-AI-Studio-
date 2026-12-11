# Deny-by-Default Permission Model (Step 48)

- Every action defaults to `denied`.
- `future-*` permissions (`future-file.write`, `future-email.send`, `future-deploy.execute`, etc.) remain `future` and cannot be granted.
- `future-system.modify` and destructive actions remain `blocked`.
