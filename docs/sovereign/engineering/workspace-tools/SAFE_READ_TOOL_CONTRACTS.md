# Safe Read Tool Contracts

- `workspace.list`: max depth `5`, max `2,000` entries, hidden files excluded by default.
- `workspace.stat`: safe metadata without absolute paths, owner IDs, or symlink targets.
- `workspace.read-text`: max `2 MiB` file, max `2,000` lines / `512 KiB` output, SHA-256 `revision_digest`.
- `workspace.search-text`: fixed-text only (no regex), max `5,000` files, `100 MiB` total, `1,000` matches.
