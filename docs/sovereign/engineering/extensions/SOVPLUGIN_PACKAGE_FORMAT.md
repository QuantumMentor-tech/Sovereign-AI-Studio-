# `.sovplugin` Package Format

- Bounded ZIP archive (`manifest.json`, `checksums.json`, optional `signature.json`, `payload/`).
- Limits: <=100 MiB package, <=250 MiB extracted, <=5,000 files, <=500-char paths.
- Blocks absolute paths, `..` traversal, symlinks, duplicate/case-folding collisions, native binaries (`.dll`, `.so`, `.dylib`, `.exe`, `.ps1`), and zip bombs.
