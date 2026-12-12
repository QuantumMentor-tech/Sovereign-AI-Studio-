# Workspace Snapshot Policy

- Ephemeral snapshots exclude `.env*`, `.git`, `.sovereign-internal`, symlinks, and reparse points.
- Limits: `20,000` entries, `500 MiB` total, `20 MiB` per file, depth `30`.
