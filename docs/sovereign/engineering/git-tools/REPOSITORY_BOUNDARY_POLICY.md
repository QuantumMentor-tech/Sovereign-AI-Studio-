# Repository Boundary Policy

Every registered Git repository must:
1. Reside inside an **active** Step 52 workspace root (`private_canonical_path` remains backend-private).
2. Have `.git` as a real directory (not a `.git` file / linked worktree / submodule pointer).
3. Not be a bare repository (`core.bare = true` is marked `unsupported`).
4. Contain no symlink/reparse-point traversal escaping the workspace root.
5. Respect Step 52 protected-file rules: protected files (`.env`, `*.pem`, `*.key`, etc.) appear in status as `protected: true` with diff content hidden.
6. Redact author/committer emails in commit history to domain/presence metadata only.
