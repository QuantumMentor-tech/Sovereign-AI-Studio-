# Workspace Root Security Boundary

- Electron Main owns the native `showOpenDialog` and issues a single-use, 5-minute UUIDv4 `selection_token`.
- Backend independently canonicalizes the path and rejects drive/filesystem roots, home directory itself, Sovereign private data directory, UNC paths, symlinks, and overlapping roots.
- `private_canonical_path` is never returned to the renderer.
