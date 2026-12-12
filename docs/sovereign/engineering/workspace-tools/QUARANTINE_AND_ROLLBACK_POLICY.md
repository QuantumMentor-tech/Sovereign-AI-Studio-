# Quarantine and Rollback Policy

- `workspace.propose-quarantine` moves items to trusted Sovereign quarantine storage outside the workspace; `workspace.restore-quarantined` restores after SHA-256 verification.
- `workspace.rollback-change` uses bounded snapshots (`<= 2 MiB` item, `<= 100` per workspace, `<= 100 MiB` total) and raises `rollback-conflict` if newer edits exist.
